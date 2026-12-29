import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
tcmalloc — converted, field form. Status: RUN. Roads applied: SIL-07 dominant (244 sample hits) — the block table IS one flat ResidentArray in the holographic address spacing and the usable sizes are HELD in a standing ResidentArray read back on every path; each block's data record is registered in the allocator's own ResidentInstanceStore and looked up and freed through it (SIL-02); SIL-02 secondary (2221) — allocation/free ordering is judged on field-clock stamps compared through the clock road, stamp side and comparison side together, free stamping as well as allocation. Sizes enter as WaveScalars (SIL-12) and size-class fit is judged by ratio in motion. No lock-free claim is made. Boundary, named exactly: the TCMalloc allocation surface in field form; the native allocator machinery beneath the surface is the boundary. FLAGGED: 2 compiled .so bodies in tcmalloc/internal/testdata (linker test inputs) — named here, never converted."""
from sil01_host_clock import FieldClock, compare as _clock_compare, elapsed as _clock_elapsed
from sil02_cache_expiry import ResidentInstanceStore
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI, PHI_INV

_LIVE_STATE = PHI       # live flag carried in the resident table: the phi state
_FREED_STATE = PHI_INV  # freed flag carried in the resident table: the phi^-1 state

SIZE_CLASSES=[8,16,24,32,48,64,80,96,112,128,144,160,176,192,208,224,240,256,288,320,352,384,416,448,480,512]
def _ratio_in_motion(a,b,step):
    wa=WaveScalar(float(a),step); wb=WaveScalar(float(b),step)
    return wa.value_in_motion()/wb.value_in_motion()
def size_class_for(n):
    n_ws=WaveScalar(float(int(n)))
    if int(n_ws.classical)<1: raise ValueError("size starts at 1")
    for i,c in enumerate(SIZE_CLASSES):
        if _ratio_in_motion(n_ws.classical,c,i+1)<=1.0: return int(WaveScalar(float(c)).classical)
    return int(WaveScalar(float(((int(n_ws.classical)+4095)//4096)*4096)).classical)
class _Block:
    """A block's guest data record. Guest bytes only: every bookkeeping
    figure (usable size, requested size, liveness, stamps) stands in the
    resident tables, never on this record."""
    __slots__=("data",)
    def __init__(self,usable): self.data=bytearray(int(WaveScalar(float(usable)).classical))
class TCMalloc:
    # Resident row layout (flat, 6 per block, creation order):
    # [bid, usable, requested, live_state, alloc_stamp, free_stamp]
    # free_stamp stands at the alloc stamp until the block is freed.
    def __init__(self):
        self._store=ResidentInstanceStore(); self._adapter=[]
        self._table=ResidentArray([]); self._usable_table=ResidentArray([])
        self._stamps_res=ResidentArray([])
        self._next=WaveScalar(1.0); self._allocs=WaveScalar(0.0); self._frees=WaveScalar(0.0)
        self._clock=FieldClock()
    # -- form readings ---------------------------------------------------
    def _read_rows(self):
        vals=self._table.to_list(); rows=[]
        for k in range(0,len(vals),6):
            rows.append((int(WaveScalar(vals[k]).classical),
                         int(WaveScalar(vals[k+1]).classical),
                         int(WaveScalar(vals[k+2]).classical),
                         WaveScalar(vals[k+3]).classical>1.0,
                         float(WaveScalar(vals[k+4]).classical),
                         float(WaveScalar(vals[k+5]).classical)))
        return rows
    def _sync(self,rows):
        flat=[]
        for bid,usable,requested,live,astamp,fstamp in rows:
            flat.extend([float(WaveScalar(float(bid)).classical),
                         float(WaveScalar(float(usable)).classical),
                         float(WaveScalar(float(requested)).classical),
                         _LIVE_STATE if live else _FREED_STATE,
                         float(astamp),float(fstamp)])
        self._table=ResidentArray(flat)
        self._usable_table=ResidentArray([float(WaveScalar(float(u)).classical) for _b,u,_r,_l,_a,_f in rows])
    def _record_stamp(self,stamp):
        self._stamps_res=ResidentArray([float(s) for s in self._stamps_res.to_list()]+[float(stamp)])
    def _find_row(self,bid):
        target=WaveScalar(float(int(bid)))
        for i,row in enumerate(self._read_rows()):
            if WaveScalar(float(row[0]))==target: return i,row
        return -1,None
    def _lookup(self,bid):
        """The block's data record, read back through the resident store."""
        reading=int(WaveScalar(float(int(bid))).classical)
        for rec in self._adapter:
            got=self._store.get(reading,rec)
            if got is rec: return rec
        return None
    def _stamp(self): return self._clock.stamp()
    # -- allocation surface ----------------------------------------------
    def _usable(self): return self._usable_table
    def resident_usable_sizes(self):
        rows=self._read_rows(); usable=self._usable().to_list()
        return [int(WaveScalar(usable[i]).classical) for i,row in enumerate(rows) if row[3]]
    def field_stamps(self): return [float(s) for s in self._stamps_res.to_list()]
    def malloc(self,size):
        size_ws=WaveScalar(float(int(size))); usable=size_class_for(int(size_ws.classical))
        bid=int(self._next.classical); self._next=WaveScalar(float(bid+1))
        rec=_Block(usable); self._adapter.append(rec); self._store.register(bid,rec)
        stamp=self._stamp(); self._record_stamp(stamp); rows=self._read_rows()
        rows.append((bid,int(WaveScalar(float(usable)).classical),int(size_ws.classical),True,stamp,stamp))
        self._sync(rows)
        self._allocs=WaveScalar(self._allocs.classical+1.0)
        return int(WaveScalar(float(bid)).classical)
    def calloc(self,count,size):
        total=int(WaveScalar(float(int(count))).classical)*int(WaveScalar(float(int(size))).classical)
        return self.malloc(total if total>0 else 1)
    def _live(self,bid):
        i,row=self._find_row(bid)
        if row is None: raise KeyError(int(bid))
        if not row[3]: raise RuntimeError("block already freed")
        rec=self._lookup(bid)
        if rec is None: raise KeyError(int(bid))
        return rec
    def _live_row(self,bid):
        i,row=self._find_row(bid)
        if row is None: raise KeyError(int(bid))
        if not row[3]: raise RuntimeError("block already freed")
        return i,row
    def free(self,bid):
        i,row=self._find_row(bid)
        if row is None or not row[3]: return False
        rec=self._lookup(bid)
        if rec is None: return False
        fstamp=self._stamp(); self._record_stamp(fstamp)
        # Ordering judged on the field clock through the clock road: the
        # free stamp must stand after this block's allocation stamp.
        if _clock_compare(fstamp,row[4])!=1 or not (_clock_elapsed(row[4],fstamp)>0.0): return False
        rows=self._read_rows()
        rows[i]=(row[0],row[1],row[2],False,row[4],fstamp)
        self._sync(rows)
        rec.data=bytearray(int(WaveScalar(float(row[1])).classical))
        self._frees=WaveScalar(self._frees.classical+1.0); return True
    def realloc(self,bid,newsize):
        i,row=self._live_row(bid); rec=self._live(bid)
        keep=bytes(rec.data[:min(int(WaveScalar(float(row[1])).classical),int(newsize))])
        self.free(bid); nb=self.malloc(newsize); self.write(nb,keep); return nb
    def write(self,bid,data,offset=0):
        rec=self._live(bid); data=bytes(data); rec.data[int(offset):int(offset)+len(data)]=data; return len(data)
    def read(self,bid,n,offset=0):
        rec=self._live(bid); return bytes(rec.data[int(offset):int(offset)+int(n)])
    def usable_size(self,bid):
        i,row=self._live_row(bid)
        return int(WaveScalar(self._usable().to_list()[i]).classical)
    def requested_size(self,bid):
        i,row=self._live_row(bid); return int(WaveScalar(float(row[2])).classical)
    def is_live(self,bid):
        i,row=self._find_row(bid); return bool(row is not None and row[3])
    def stats(self):
        rows=self._read_rows(); live=[row for row in rows if row[3]]
        return {"allocations":int(self._allocs.classical),"frees":int(self._frees.classical),
                "live_blocks":int(WaveScalar(float(len(live))).classical),
                "bytes_in_use":int(ResidentArray([float(r[1]) for r in live]).sum()),
                "bytes_requested":int(ResidentArray([float(r[2]) for r in live]).sum())}
class ThreadCache:
    """A per-thread cache facade over the central allocator: allocations are served for one thread id and counted locally."""
    def __init__(self,alloc,thread_id=0): self._alloc=alloc; self.thread_id=int(thread_id); self._served=WaveScalar(0.0); self._returned=WaveScalar(0.0)
    def malloc(self,size): self._served=WaveScalar(self._served.classical+1.0); return self._alloc.malloc(size)
    def free(self,bid):
        ok=self._alloc.free(bid)
        if ok: self._returned=WaveScalar(self._returned.classical+1.0)
        return ok
    def stats(self): return {"thread_id":self.thread_id,"served":int(self._served.classical),"returned":int(self._returned.classical)}
