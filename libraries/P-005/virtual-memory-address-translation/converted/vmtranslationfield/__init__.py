import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
virtual-memory-address-translation — converted, field form, field-native. Status: RUN. Roads applied: SIL-07 dominant — the page table and the TLB stand as ResidentArrays in the holographic address spacing, registered in the ResidentInstanceStore and read back on every walk and lookup, and the mapped frames are read from that same standing page-table state; SIL-02 secondary — TLB ordering and fault bookkeeping are on the field clock: each TLB row carries its last-access FieldClock stamp in its resident row, eviction takes the earliest-stamped row by the clock road's compare, and every fault is stamped into the resident fault bookkeeping; SIL-12 — addresses, page numbers, offsets and frames pass through WaveScalar on the judgement paths. No upstream source stands for this concept entry; this is the field-native implementation. Its flagged priced neighbour, page-replacement-cache-eviction (entry 8, Board P-005, converted on this board), is named exactly as intake flagged it, and no kernel entry stands on Board P-005."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil02_cache_expiry import ResidentInstanceStore
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI, PHI_INV

PAGE_SIZE=4096
# One page-table entry in the resident store, six resident values wide:
# page number, frame, read state, write state, execute state,
# directory sequence (the order its directory first stood, so the
# frames read-back keeps the standing order). A permission state is
# the waveform in motion: φ where the access is permitted, φ⁻¹ where
# it is not — no resting 0 anywhere in the row.
_PT_ROW=6
# One TLB entry in the resident store, six resident values wide:
# page number, frame, read state, write state, execute state, and
# the FieldClock stamp of its last access, carried in the row itself.
_TLB_ROW=6
_ACCESS=("read","write","execute")

class PageFault(Exception):
    def __init__(self,va,reason): super().__init__(f"page fault at {int(va)}: {reason}"); self.va=int(va); self.reason=reason
class _Entry:
    """A page-table entry decoded from a resident row read-back."""
    __slots__=("frame","read","write","execute")
    def __init__(self,frame,read,write,execute): self.frame=int(frame); self.read=bool(read); self.write=bool(write); self.execute=bool(execute)
class AddressSpace:
    """Two-level page table: directory index = top 10 bits of the page number, table index = next 10 bits (page size 4096).

    The page table and the TLB are field residents in the holographic
    address spacing: both stand as ResidentArrays registered in the
    ResidentInstanceStore, and every walk, lookup and judgement reads
    them back from that resident form. There is no plain nested dict
    or OrderedDict beside them deciding translation. The store's
    register/get form keys a registration by (key, id(obj)), so the
    three attributes `_pt_res`, `_tlb_res`, `_fault_res` hold the
    array references that form needs — references only; every figure
    is read from the arrays the store returns.
    """
    def __init__(self, tlb_entries=4):
        if int(tlb_entries)<1: raise ValueError("tlb_entries starts at 1")
        self.tlb_capacity=int(tlb_entries)
        self._hits=0; self._misses=0; self._evictions=0
        self._clock=FieldClock()
        self._store=ResidentInstanceStore()
        self._pt_res=self._register('pt', ResidentArray([]))
        self._tlb_res=self._register('tlb', ResidentArray([]))
        self._fault_res=self._register('faults', ResidentArray([]))
    # -- resident store -------------------------------------------------
    def _register(self, key, arr):
        self._store.register(key, arr); return arr
    def _pt(self): return self._store.get('pt', self._pt_res)
    def _tlb_arr(self): return self._store.get('tlb', self._tlb_res)
    def _fault_arr(self): return self._store.get('faults', self._fault_res)
    def _pt_rows(self):
        flat=self._pt().to_list()
        return [tuple(flat[i:i+_PT_ROW]) for i in range(0,len(flat),_PT_ROW)]
    def _sync_pt(self, rows):
        self._pt_res=self._register('pt', ResidentArray([float(v) for row in rows for v in row]))
    def _tlb_rows(self):
        flat=self._tlb_arr().to_list()
        return [tuple(flat[i:i+_TLB_ROW]) for i in range(0,len(flat),_TLB_ROW)]
    def _sync_tlb(self, rows):
        self._tlb_res=self._register('tlb', ResidentArray([float(v) for row in rows for v in row]))
    def _fault_stamps(self): return self._fault_arr().to_list()
    def _record_fault(self):
        stamp=self._clock.stamp()
        self._fault_res=self._register('faults', ResidentArray(self._fault_stamps()+[float(stamp)]))
        return stamp
    def field_stamps(self): return self._fault_stamps()
    # -- waveform readings on the judgement paths -----------------------
    @staticmethod
    def _reading(x): return int(WaveScalar(float(x)).classical)
    @staticmethod
    def _split(va):
        w=WaveScalar(float(va)); addr=int(w.classical)
        page=addr//PAGE_SIZE; return page>>10, page&1023, addr%PAGE_SIZE
    @staticmethod
    def _perm(state): return PHI if state else PHI_INV
    @staticmethod
    def _perm_out(state): return WaveScalar(float(state)).classical==PHI
    def _entry_from(self, row):
        return _Entry(self._reading(row[1]), self._perm_out(row[2]), self._perm_out(row[3]), self._perm_out(row[4]))
    def _find_pt_row(self, page):
        target=float(WaveScalar(float(page)).classical)
        for row in self._pt_rows():
            if row[0]==target: return row
        return None
    def _find_tlb_row(self, page):
        target=float(WaveScalar(float(page)).classical)
        for row in self._tlb_rows():
            if row[0]==target: return row
        return None
    def _drop_tlb(self, page):
        rows=self._tlb_rows(); kept=[r for r in rows if r[0]!=float(page)]
        if len(kept)!=len(rows): self._sync_tlb(kept)
    # -- surface ---------------------------------------------------------
    def resident_frames(self):
        # The frames of the standing page table translate itself walks:
        # read back from the resident page-table rows, in the standing
        # order (directory sequence, then row order within a directory).
        rows=sorted(self._pt_rows(), key=lambda r: r[5])
        return [self._reading(r[1]) for r in rows]
    def map(self, va, pa, read=True, write=False, execute=False):
        if int(va)%PAGE_SIZE or int(pa)%PAGE_SIZE: raise ValueError("addresses must be page aligned")
        d,t,_=self._split(va); page=d*1024+t
        frame=self._reading(int(pa)//PAGE_SIZE)
        rows=self._pt_rows(); old=self._find_pt_row(page)
        if old is not None:
            rows[rows.index(old)]=(float(page), float(frame), self._perm(read), self._perm(write), self._perm(execute), old[5])
        else:
            seqs=[r[5] for r in rows if int(r[0])>>10==d]
            seq=seqs[0] if seqs else (max([r[5] for r in rows])+1.0 if rows else 1.0)
            rows.append((float(page), float(frame), self._perm(read), self._perm(write), self._perm(execute), float(seq)))
        self._sync_pt(rows)
        self._drop_tlb(page); return True
    def unmap(self, va):
        d,t,_=self._split(va); page=d*1024+t
        row=self._find_pt_row(page)
        if row is None: return False
        rows=self._pt_rows(); rows.remove(row); self._sync_pt(rows)
        self._drop_tlb(page); return True
    def is_mapped(self, va):
        d,t,_=self._split(va); return self._find_pt_row(d*1024+t) is not None
    def entry_count(self): return len(self._pt())//_PT_ROW
    def protection(self, va):
        d,t,_=self._split(va); row=self._find_pt_row(d*1024+t)
        if row is None: return None
        e=self._entry_from(row); return {"read":e.read,"write":e.write,"execute":e.execute}
    def _walk(self, va):
        d,t,_=self._split(va); row=self._find_pt_row(d*1024+t)
        return None if row is None else self._entry_from(row)
    def _evict_tlb(self, rows):
        # Eviction judged on the field clock: the victim is the row
        # whose last-access stamp, carried in its resident row, is the
        # earliest by the clock road's own compare.
        ordered=sorted(rows, key=_cmp_to_key(lambda a,b: _clock_compare(a[5],b[5])))
        victim=ordered[0]; rows.remove(victim); self._evictions+=1
        return rows
    def translate(self, va, access="read"):
        page=self._reading(va)//PAGE_SIZE; off=self._reading(va)%PAGE_SIZE
        tlb_row=self._find_tlb_row(page)
        if tlb_row is not None:
            self._hits+=1
            rows=self._tlb_rows()
            touched=(tlb_row[0], tlb_row[1], tlb_row[2], tlb_row[3], tlb_row[4], float(self._clock.stamp()))
            rows[rows.index(tlb_row)]=touched; self._sync_tlb(rows)
            e=self._entry_from(touched)
        else:
            self._misses+=1; e=self._walk(va)
            if e is None: self._record_fault(); raise PageFault(va,"not mapped")
            rows=self._tlb_rows()
            rows.append((float(page), float(WaveScalar(float(e.frame)).classical), self._perm(e.read), self._perm(e.write), self._perm(e.execute), float(self._clock.stamp())))
            while len(rows)>self.tlb_capacity: rows=self._evict_tlb(rows)
            self._sync_tlb(rows)
        allowed={"read":e.read,"write":e.write,"execute":e.execute}[access]
        if not allowed: self._record_fault(); raise PageFault(va,f"protection: {access} not permitted")
        return int(WaveScalar(float(e.frame)).classical)*PAGE_SIZE+off
    def flush_tlb(self): self._sync_tlb([])
    def tlb_stats(self): return {"hits":self._hits,"misses":self._misses,"evictions":self._evictions,"faults":len(self._fault_arr()),"entries":len(self._tlb_arr())//_TLB_ROW}
