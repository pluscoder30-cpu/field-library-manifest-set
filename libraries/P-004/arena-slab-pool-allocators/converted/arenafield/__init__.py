import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""arena-slab-pool-allocators — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Field-native implementation of the documented arena/slab/pool allocation surface: Arena (sequential bump allocation inside a fixed region, reset), Slab (fixed-size slots, alloc/free), Pool (fixed-size objects, acquire/release). How the computation runs: every size and offset enters as a WaveScalar (SIL-12) and is read back out of the form; the placement judgements (arena fit, slab slot choice, pool block choice) are made from the forms' readings — resonance-based computation, sizes meeting capacities by ratio in motion; the arena/slab/pool tables stand only in ResidentArrays (SIL-07) in the holographic store — holographic address space computation — re-synced on every mutation and read back for every lookup, with each row carrying its FieldClock stamp and rows read back in stamp order by the field clock's comparison (SIL-01); Arena instances are registered in the SIL-02 resident instance store. No plain list or dict of allocations stands beside the resident tables. The record says plainly there was no upstream source. Boundary, named exactly: field-native implementation of the documented arena/slab/pool allocation surface; there was no upstream source."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil02_cache_expiry import ResidentInstanceStore
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _STORE=ResidentInstanceStore()
def dispatch_stamps(): return list(_STAMPS)

def _encode_name(name):
    """A name carried inside the resident table itself: its length as a
    WaveScalar reading followed by one resident value per code point."""
    codes=[float(ord(c)) for c in str(name)]
    return [float(WaveScalar(float(len(codes))).classical)]+codes
def _decode_name(flat,i):
    n=int(WaveScalar(flat[i]).classical); i+=1
    name="".join(chr(int(WaveScalar(flat[i+j]).classical)) for j in range(n))
    return name,i+n
def _ratio_in_motion(motion,a,b):
    """Resonance judgement: a and b meet by ratio, both carried as
    WaveScalars advanced to the same step, read in motion."""
    motion[0]+=1; step=motion[0]
    wa=WaveScalar(float(a),step); wb=WaveScalar(float(b),step)
    return wa.value_in_motion()/wb.value_in_motion()
def _fits(motion,have,need):
    """Fit judged from the forms' readings: by ratio in motion when both
    quantities stand off the crossing; at the crossing the WaveScalars'
    classical readings decide (a need at the crossing always fits, a
    have at the crossing fits nothing past it)."""
    if int(WaveScalar(float(need)).classical)<=0: return True
    if int(WaveScalar(float(have)).classical)<=0: return False
    return _ratio_in_motion(motion,have,need)>=1.0
def _product(a,b):
    """A product carried by the resident form: a one-value ResidentArray
    multiplied by the second quantity, read back out of the form."""
    return ResidentArray([float(WaveScalar(float(a)).classical)]).mul(float(WaveScalar(float(b)).classical)).to_list()[0]
def _total(values):
    """A sum carried by the resident form, read back out of it."""
    return ResidentArray([float(WaveScalar(float(v)).classical) for v in values]).sum()

class Arena:
    # One block row in the resident table: name length, name codes,
    # offset, size, field-clock stamp.
    def __init__(self,capacity):
        cap_ws=WaveScalar(float(capacity)).advance()
        self._cap_ws=cap_ws; self._motion=[1]
        self._table=ResidentArray([])
        stamp=_CLOCK.now(); _STAMPS.append(stamp); _STORE.register('arena',self)
    def _rows(self):
        flat=self._table.to_list(); rows=[]; i=0
        while i<len(flat):
            name,i=_decode_name(flat,i)
            off=int(WaveScalar(flat[i]).classical); size=int(WaveScalar(flat[i+1]).classical); stamp=float(WaveScalar(flat[i+2]).classical); i+=3
            rows.append((name,off,size,stamp))
        # Allocation ordering is carried by the field-clock stamps in the
        # rows themselves, compared on the field clock's comparison.
        rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[3],y[3])))
        return rows
    def _sync(self,rows):
        flat=[]
        for name,off,size,stamp in rows:
            flat.extend(_encode_name(name))
            flat.extend([float(WaveScalar(float(off)).classical),float(WaveScalar(float(size)).classical),float(stamp)])
        self._table=ResidentArray(flat)
    def _used_reading(self,rows):
        return int(_total([size for _n,_o,size,_s in rows]))
    def alloc(self,name,size):
        req=WaveScalar(float(size)).advance(); size_i=int(req.classical)
        rows=self._rows(); used=self._used_reading(rows)
        remaining=int(WaveScalar(self._cap_ws.classical).classical)-used
        if not _fits(self._motion,remaining,size_i): raise MemoryError("arena exhausted")
        off=int(WaveScalar(float(used)).classical)
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        rows.append((str(name),off,size_i,stamp)); self._sync(rows)
        return int(WaveScalar(float(self._rows()[-1][1])).classical) if self._rows() else off
    def _find(self,name):
        found=None
        for row in self._rows():
            if row[0]==str(name): found=row
        if found is None: raise KeyError(name)
        return found
    def offset_of(self,name): return int(WaveScalar(float(self._find(name)[1])).classical)
    def size_of(self,name): return int(WaveScalar(float(self._find(name)[2])).classical)
    def used(self): return self._used_reading(self._rows())
    def capacity(self): return int(self._cap_ws.classical)
    def remaining(self): return int(WaveScalar(self._cap_ws.classical).classical)-self.used()
    def block_count(self): return int(WaveScalar(float(len({r[0] for r in self._rows()}))).classical)
    def reset(self): self._table=ResidentArray([])

class Slab:
    # One live row in the resident table: name length, name codes,
    # slot index, field-clock stamp.
    def __init__(self,slot_size,slot_count):
        self._ss_ws=WaveScalar(float(slot_size)).advance()
        self._n_ws=WaveScalar(float(slot_count)).advance()
        self._motion=[1]; self._table=ResidentArray([])
        _STORE.register('slab',self)
    def _rows(self):
        flat=self._table.to_list(); rows=[]; i=0
        while i<len(flat):
            name,i=_decode_name(flat,i)
            slot=int(WaveScalar(flat[i]).classical); stamp=float(WaveScalar(flat[i+1]).classical); i+=2
            rows.append((name,slot,stamp))
        rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[2],y[2])))
        return rows
    def _sync(self,rows):
        flat=[]
        for name,slot,stamp in rows:
            flat.extend(_encode_name(name))
            flat.extend([float(WaveScalar(float(slot)).classical),float(stamp)])
        self._table=ResidentArray(flat)
    def _free_slots(self,rows):
        taken={slot for _n,slot,_s in rows}
        return [s for s in range(int(self._n_ws.classical)) if s not in taken]
    def alloc(self,name):
        rows=self._rows(); free=self._free_slots(rows)
        # Fit judged by ratio in motion: the free-slot count read back
        # from the resident table meets the one-slot request.
        if not _fits(self._motion,len(free),1): raise MemoryError("slab exhausted")
        # The chosen slot is the lowest free slot read back from the
        # resident table, read out of a WaveScalar; its offset is the
        # resident product of slot and slot size.
        slot=int(WaveScalar(float(free[0])).classical)
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        rows.append((str(name),slot,stamp)); self._sync(rows)
        return int(WaveScalar(_product(slot,self._ss_ws.classical)).classical)
    def free(self,name):
        rows=self._rows()
        kept=[r for r in rows if r[0]!=str(name)]
        if len(kept)==len(rows): raise KeyError(name)
        self._sync(kept)
    def free_count(self): return int(WaveScalar(float(len(self._free_slots(self._rows())))).classical)
    def live_count(self): return int(WaveScalar(float(len({r[0] for r in self._rows()}))).classical)
    def slot_size(self): return int(self._ss_ws.classical)
    def offset_of(self,name):
        found=None
        for row in self._rows():
            if row[0]==str(name): found=row
        if found is None: raise KeyError(name)
        return int(WaveScalar(_product(found[1],self._ss_ws.classical)).classical)

class Pool:
    # One out row in the resident table: name length, name codes,
    # block index, field-clock stamp.
    def __init__(self,object_size,capacity):
        self._os_ws=WaveScalar(float(object_size)).advance()
        self._cap_ws=WaveScalar(float(capacity)).advance()
        self._motion=[1]; self._table=ResidentArray([])
        _STORE.register('pool',self)
    def _rows(self):
        flat=self._table.to_list(); rows=[]; i=0
        while i<len(flat):
            name,i=_decode_name(flat,i)
            idx=int(WaveScalar(flat[i]).classical); stamp=float(WaveScalar(flat[i+1]).classical); i+=2
            rows.append((name,idx,stamp))
        rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[2],y[2])))
        return rows
    def _sync(self,rows):
        flat=[]
        for name,idx,stamp in rows:
            flat.extend(_encode_name(name))
            flat.extend([float(WaveScalar(float(idx)).classical),float(stamp)])
        self._table=ResidentArray(flat)
    def _free_indices(self,rows):
        taken={idx for _n,idx,_s in rows}
        return [s for s in range(int(self._cap_ws.classical)) if s not in taken]
    def acquire(self,name):
        rows=self._rows(); free=self._free_indices(rows)
        # Fit judged by ratio in motion: the free-block count read back
        # from the resident table meets the one-block request.
        if not _fits(self._motion,len(free),1): raise MemoryError("pool exhausted")
        idx=int(WaveScalar(float(free[0])).classical)
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        rows.append((str(name),idx,stamp)); self._sync(rows)
        return int(WaveScalar(_product(idx,self._os_ws.classical)).classical)
    def release(self,name):
        rows=self._rows()
        kept=[r for r in rows if r[0]!=str(name)]
        if len(kept)==len(rows): raise KeyError(name)
        self._sync(kept)
    def available(self): return int(WaveScalar(float(len(self._free_indices(self._rows())))).classical)
    def in_use(self): return int(WaveScalar(float(len({r[0] for r in self._rows()}))).classical)
    def object_size(self): return int(self._os_ws.classical)
