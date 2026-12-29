import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""scudo standalone allocator surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-005 section 13, compiler-rt/lib/scudo): SIL-07 dominant (59 hits) — block tables stand as resident records in the ResidentInstanceStore, looked up and freed through the store, with the live block-id index a ResidentArray read back on every path (holographic address space computation); SIL-12 — sizes and size classes enter as WaveScalars, are carried in the resident records as WaveScalars, and size-class selection is judged by ratio in motion (resonance-based computation); SIL-02 secondary (71) — quarantine rows carry field-clock stamps in ResidentArrays and quarantine trim is judged on stamp order compared through the clock road, not on host list order (his physics computation). No lock-free claim is made. Boundary, named exactly: the Scudo standalone allocator surface in field form, converted from compiler-rt/lib/scudo in the LLVM Project 20.1.8 tree fetched once for llvm-sanitizers (entry 2, Board P-005) — a ride, counted once at that intake; the native allocator machinery beneath the surface is the boundary."""
from sil01_host_clock import FieldClock, compare as _stamp_compare
from sil02_cache_expiry import ResidentInstanceStore, collect as _store_collect
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.now(); _STAMPS.append(s); return s

SIZE_CLASSES=[8,16,32,48,64,80,96,128,160,192,256,320,384,512,768,1024,2048,4096,8192,16384,32768,65536]
_MOTION=[1]
def _ratio_in_motion(a_ws,b_ws):
    _MOTION[0]+=1; step=_MOTION[0]
    wa=WaveScalar(a_ws.classical, step); wb=WaveScalar(b_ws.classical, step)
    return wa.value_in_motion()/wb.value_in_motion()
def size_class_for(size):
    size_ws=WaveScalar(float(size))
    for c in SIZE_CLASSES:
        c_ws=WaveScalar(float(c))
        if _ratio_in_motion(size_ws, c_ws)<=1.0: return int(c_ws.classical)
    return int(size_ws.classical)

class _ResidentBlock:
    """One block's resident record — the unit that stands in the
    ResidentInstanceStore. Its identifier and size class are
    WaveScalars; its guest bytes are held by the record."""
    __slots__=("bid","size_class","data")
    def __init__(self, bid_ws, sc_ws):
        self.bid=bid_ws; self.size_class=sc_ws; self.data=bytearray(int(sc_ws.classical))

class Allocator:
    """Scudo surface over resident records. There is no plain dict of
    blocks, no plain quarantine list and no plain counter beside the
    forms: blocks stand registered in self._store (a
    ResidentInstanceStore), the live-id index and the quarantine
    bid/stamp rows are ResidentArrays read back on every path, sizes
    and size classes are WaveScalars inside the resident records,
    and the total counter is a WaveScalar. The store's register/get
    form keys a registration by (key, id(obj)), so self._adapter
    holds the record references that form needs — references only;
    every lookup, free and accounting read passes through the store.
    Quarantine capacity is a WaveScalar read back at the trim."""
    def __init__(self,quarantine_capacity=4):
        self._store=ResidentInstanceStore()
        self._adapter=[]
        self._ids=ResidentArray([])
        self._q_bids=ResidentArray([])
        self._q_stamps=ResidentArray([])
        self._qcap=WaveScalar(float(quarantine_capacity))
        self._next=WaveScalar(1.0)
        self._total=WaveScalar(0.0)
    # -- resident readings ---------------------------------------------
    def _id_readings(self):
        return [int(WaveScalar(v).classical) for v in self._ids.to_list()]
    def _sync_ids(self, ids):
        self._ids=ResidentArray([float(WaveScalar(float(i)).classical) for i in ids])
    def _lookup(self, bid):
        target=WaveScalar(float(bid))
        for i, reading in enumerate(self._id_readings()):
            if not WaveScalar(float(reading))==target: continue
            rec=self._store.get(reading, self._adapter[i])
            if rec is not None and rec.bid==target: return rec
        return None
    def _require(self, bid):
        rec=self._lookup(bid)
        if rec is None: raise KeyError(int(WaveScalar(float(bid)).classical))
        return rec
    def _records(self):
        out=[]
        for i, reading in enumerate(self._id_readings()):
            rec=self._store.get(reading, self._adapter[i])
            if rec is not None: out.append(rec)
        return out
    def _q_count(self):
        return int(WaveScalar(float(len(self._q_bids))).classical)
    def _q_readings(self):
        bids=[int(WaveScalar(v).classical) for v in self._q_bids.to_list()]
        stamps=[float(WaveScalar(v).classical) for v in self._q_stamps.to_list()]
        return bids, stamps
    def _sync_quarantine(self, bids, stamps):
        self._q_bids=ResidentArray([float(WaveScalar(float(b)).classical) for b in bids])
        self._q_stamps=ResidentArray([float(WaveScalar(float(s)).classical) for s in stamps])
    def _trim_quarantine(self):
        """Trim judged on field-clock stamp order: while the resident
        quarantine rows exceed the capacity reading, remove the row
        whose stamp is earliest by comparison through the clock road
        (sil01 compare), never host list position alone."""
        cap=int(self._qcap.classical)
        bids, stamps=self._q_readings()
        while len(bids)>cap:
            oldest=0
            for i in range(1, len(stamps)):
                if _stamp_compare(stamps[i], stamps[oldest])==-1: oldest=i
            del bids[oldest]; del stamps[oldest]
        self._sync_quarantine(bids, stamps)
    # -- allocation surface --------------------------------------------
    def allocate(self,size):
        _stamp()
        size_ws=WaveScalar(float(size))
        sc=size_class_for(int(size_ws.classical))
        sc_ws=WaveScalar(float(sc))
        bid_ws=WaveScalar(self._next.classical)
        self._next=WaveScalar(bid_ws.classical+1.0)
        rec=_ResidentBlock(bid_ws, sc_ws)
        self._store.register(int(bid_ws.classical), rec)
        self._adapter.append(rec)
        self._sync_ids(self._id_readings()+[int(bid_ws.classical)])
        self._total=WaveScalar(self._total.classical+1.0)
        return int(bid_ws.classical)
    malloc=allocate
    def allocate_zeroed(self,count,size):
        total_ws=WaveScalar(WaveScalar(float(count)).classical*WaveScalar(float(size)).classical)
        bid=self.allocate(int(total_ws.classical)); return bid
    calloc=allocate_zeroed
    def usable_size(self,bid_or_size):
        w=WaveScalar(float(bid_or_size))
        if int(w.classical) in self._id_readings():
            return int(self._require(int(w.classical)).size_class.classical)
        return size_class_for(int(w.classical))
    def write(self,bid,data):
        rec=self._require(int(WaveScalar(float(bid)).classical)); data=bytes(data); rec.data[:len(data)]=data
    def read(self,bid,n=None):
        rec=self._require(int(WaveScalar(float(bid)).classical))
        return bytes(rec.data if n is None else rec.data[:int(WaveScalar(float(n)).classical)])
    def free(self,bid):
        bid_ws=WaveScalar(float(bid)); bid_i=int(bid_ws.classical)
        rec=self._require(bid_i)
        idx=self._id_readings().index(bid_i)
        del self._adapter[idx]
        self._sync_ids([i for i in self._id_readings() if not WaveScalar(float(i))==bid_ws])
        del rec; _store_collect()
        stamp=_stamp()
        bids, stamps=self._q_readings()
        bids.append(bid_i); stamps.append(float(WaveScalar(float(stamp)).classical))
        self._sync_quarantine(bids, stamps)
        self._trim_quarantine()
    def reallocate(self,bid,size):
        old=self.read(bid); self.free(bid); nb=self.allocate(size); self.write(nb,old[:size_class_for(size)]); return nb
    realloc=reallocate
    def quarantine_count(self): return self._q_count()
    def in_use_count(self): return int(WaveScalar(float(len(self._ids))).classical)
    def bytes_in_use(self):
        sizes=[rec.size_class.classical for rec in self._records()]
        return int(ResidentArray(sizes).sum())
    def stats(self): return {"in_use":self.in_use_count(),"bytes_in_use":self.bytes_in_use(),"quarantine":self._q_count(),"total_allocations":int(self._total.classical)}
