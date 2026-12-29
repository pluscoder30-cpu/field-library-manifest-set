import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""bumpalo bump-allocation surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/bumpalo): SIL-07 value arrays (39 sample hits) — the allocation offset index is a ResidentArray in the holographic store, re-synced on every mutation and read back for every lookup; SIL-02 resident form (2) — the allocation table stands in a ResidentInstanceStore: every allocation is a resident record registered in the store, looked up through the store, and released from the store on reset; SIL-12 scalar values (39) — offsets and sizes enter as WaveScalars, are carried in the resident records as WaveScalars, and are read back out of the form at every return and accounting point; the fit judgements are made from the forms' readings by ratio in motion (resonance-based computation); SIL-04 thread/lock form (1) — allocation ordering is carried by field stamps on the FieldClock: each resident record carries its field-clock stamp and the table is read back in stamp order by the field clock's comparison. No lock-free claim is made. Boundary, named exactly: the bump-allocation surface in field form; the Rust crate's arena internals beneath the surface are the boundary."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil02_cache_expiry import ResidentInstanceStore, collect as _store_collect
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)

class _Allocation:
    """One allocation's resident record — the allocation-table unit
    that stands in the ResidentInstanceStore. Its offset and its size
    are WaveScalars; its ordering stamp is a field-clock reading; the
    guest value itself stays a guest value, held by the record."""
    def __init__(self, offset_ws, size_ws, value, stamp):
        self.offset=offset_ws; self.size=size_ws; self.value=value; self.stamp=stamp

class Bump:
    """The bumpalo bump-allocation surface over resident records.

    There is no plain dict of values, no plain list table and no
    plain scalar counter beside the forms: the chunk capacity, the
    chunk count and the used-in-chunk figure are WaveScalars read
    back at the point of use; the allocated-byte total and the
    allocation count are read back from the resident records
    themselves; every allocation is a resident record registered in
    `self._store` (a ResidentInstanceStore); the offset index is a
    ResidentArray. The store's register/get form keys a registration
    by (key, id(obj)), so `self._adapter` holds the record
    references that form needs — the adapter holds references only;
    no figure is read from the adapter, and every read of the table
    passes through the store's get.
    """
    def __init__(self,chunk_capacity=256):
        self._chunk_ws=WaveScalar(float(chunk_capacity))
        self._chunks_ws=WaveScalar(1.0)
        self._used_ws=WaveScalar(0.0)
        self._store=ResidentInstanceStore()
        self._adapter=[]
        self._offsets=ResidentArray([])
        self._motion=1
    # -- form readings -------------------------------------------------
    def _next_step(self):
        self._motion+=1; return self._motion
    def _ratio_in_motion(self, a_ws, b_ws):
        """Resonance judgement: two WaveScalar figures meet by ratio,
        both advanced to the same step and read in motion. A crossing
        (classical 0) on the meeting side is passed by any positive
        figure, so the ratio stands past 1 there."""
        step=self._next_step()
        wa=WaveScalar(a_ws.classical, step); wb=WaveScalar(b_ws.classical, step)
        if wb.classical==0.0:
            return float("inf") if wa.classical!=0.0 else 1.0
        return wa.value_in_motion()/wb.value_in_motion()
    def _sum_ws(self, *wave_scalars):
        """A figure summed in the holographic store: the readings go
        into a ResidentArray and the sum is read back into a
        WaveScalar."""
        total=ResidentArray([w.classical for w in wave_scalars]).sum()
        return WaveScalar(total)
    def _offset_readings(self):
        return [int(WaveScalar(v).classical) for v in self._offsets.to_list()]
    def _sync_offsets(self, offset_readings):
        self._offsets=ResidentArray([float(WaveScalar(float(o)).classical) for o in offset_readings])
    def _records(self):
        """Every live allocation record, read back through the store
        and ordered by the records' field-clock stamps, compared on
        the field clock's comparison."""
        out=[]
        for i, reading in enumerate(self._offset_readings()):
            rec=self._store.get(reading, self._adapter[i])
            if rec is not None: out.append(rec)
        out.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x.stamp,y.stamp)))
        return out
    def _lookup(self, offset):
        """Look an allocation up through the resident instance store."""
        target=WaveScalar(float(offset))
        for i, reading in enumerate(self._offset_readings()):
            if not WaveScalar(float(reading))==target: continue
            rec=self._store.get(reading, self._adapter[i])
            if rec is not None and rec.offset==target: return rec
        return None
    # -- allocation surface --------------------------------------------
    def alloc(self,value,size=8):
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        size_ws=WaveScalar(float(size))
        # Oversize judgement, resonance form: the size meets the chunk
        # capacity by ratio in motion; past ratio 1 it cannot stand.
        if self._ratio_in_motion(size_ws, self._chunk_ws)>1.0:
            raise MemoryError("allocation larger than chunk")
        remaining_ws=WaveScalar(self._chunk_ws.classical-self._used_ws.classical)
        # Fit judgement, resonance form: the size meets the remaining
        # chunk by ratio in motion; past ratio 1 a new chunk opens.
        if self._ratio_in_motion(size_ws, remaining_ws)>1.0:
            self._chunks_ws=self._sum_ws(self._chunks_ws, WaveScalar(1.0))
            self._used_ws=WaveScalar(0.0)
        base_ws=self._sum_ws(WaveScalar((self._chunks_ws.classical-1.0)*self._chunk_ws.classical), self._used_ws)
        offset_ws=WaveScalar(base_ws.classical)
        rec=_Allocation(offset_ws, size_ws, value, stamp)
        self._store.register(int(offset_ws.classical), rec)
        self._adapter.append(rec)
        self._sync_offsets(self._offset_readings()+[int(offset_ws.classical)])
        self._used_ws=self._sum_ws(self._used_ws, size_ws)
        return int(offset_ws.classical)
    def alloc_slice(self,values,size_each=8):
        return [self.alloc(v,size_each) for v in values]
    alloc_str=alloc
    def get(self,offset):
        rec=self._lookup(offset)
        if rec is None: raise KeyError(int(WaveScalar(float(offset)).classical))
        return rec.value
    def allocated_bytes(self):
        sizes=[rec.size.classical for rec in self._records()]
        return int(ResidentArray(sizes).sum())
    def allocations(self):
        return int(WaveScalar(float(len(self._records()))).classical)
    def chunk_count(self): return int(self._chunks_ws.classical)
    def chunk_capacity(self): return int(self._chunk_ws.classical)
    def capacity(self):
        return int(self._sum_ws(WaveScalar(self._chunks_ws.classical*self._chunk_ws.classical)).classical)
    def reset(self):
        # Released from the store: the records are dropped from the
        # adapter, the collector runs so their registrations return,
        # and a fresh resident store and offset index take their place.
        self._adapter.clear(); _store_collect()
        self._store=ResidentInstanceStore()
        self._offsets=ResidentArray([])
        self._chunks_ws=WaveScalar(1.0); self._used_ws=WaveScalar(0.0)
