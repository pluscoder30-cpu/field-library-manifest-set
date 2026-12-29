import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""mimalloc — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied: SIL-07 value arrays — the allocation table is held as one ResidentArray in the holographic address spacing in the holographic store, re-synced on every mutation and read back for every lookup, free, and stats figure; SIL-12 scalar values — the requested size enters as a WaveScalar, is advanced in motion, and the usable size is resolved from its reading by ratio against the 8-byte rung; SIL-02 cache/expiry — allocation ordering is carried by field-clock stamps held in the resident rows and compared on the field clock's comparison. No lock-free claim. Boundary: the mimalloc allocation surface in field form; the native allocator machinery beneath the surface is the boundary; the 6 compiled bodies under mimalloc-2.1.7/bin/ are named in the record, never converted."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.now(); _STAMPS.append(s); return s
VERSION="2.1.7"
# One allocation row in the resident table, four resident values wide:
# handle, usable size, requested size, field-clock stamp.
_ROW=4
def _usable_from_wave(w):
    """Resolve the usable size from a WaveScalar's reading.

    The scalar is advanced (the waveform in motion, phi / phi^-1), its
    classical reading is taken, and it meets the 8-byte rung by ratio:
    the usable size is the smallest whole number of rungs whose reading
    stands at ratio >= 1 to the requested size's reading, read out of a
    WaveScalar of that rung count times the rung.
    """
    wm=w.advance()
    n=int(wm.classical)
    if n<=0: raise ValueError("size must be positive")
    rungs=int(WaveScalar(float(-(-n//8))).classical)
    return int(WaveScalar(float(rungs*8)).classical)
def usable_size(size):
    return _usable_from_wave(WaveScalar(float(size)))
class Mimalloc:
    """The mimalloc allocation surface: malloc/calloc/free/realloc,
    aligned allocation, usable size and version.

    The allocation table is the ResidentArray `self._table` and nothing
    else: there is no plain dict of allocations beside it. Every lookup
    and every stats figure is read back from the resident form
    (to_list() at the boundary); every mutation rebuilds and re-syncs
    the ResidentArray from the rows read out of it.
    """
    def __init__(self): self._table=ResidentArray([]); self._next=1
    def _rows(self):
        flat=self._table.to_list()
        rows=[tuple(flat[i:i+_ROW]) for i in range(0,len(flat),_ROW)]
        # Allocation ordering is carried by the field-clock stamps in
        # the rows themselves, compared on the field clock's comparison.
        rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[3],y[3])))
        return rows
    def _sync(self, rows):
        self._table=ResidentArray([float(v) for row in rows for v in row])
    def _find(self, handle):
        h=float(handle)
        for row in self._rows():
            if row[0]==h: return row
        return None
    def malloc(self,size):
        stamp=_stamp()
        w=WaveScalar(float(size))
        u=_usable_from_wave(w)
        requested=int(w.classical)
        h=int(WaveScalar(float(self._next)).classical); self._next+=1
        rows=self._rows(); rows.append((float(h),float(u),float(requested),float(stamp))); self._sync(rows)
        return h
    def calloc(self,count,size):
        total=int(WaveScalar(float(count)).classical*WaveScalar(float(size)).classical)
        return self.malloc(total)
    def free(self,h):
        rows=self._rows()
        kept=[row for row in rows if row[0]!=float(int(h))]
        if len(kept)==len(rows): return False
        self._sync(kept); return True
    def realloc(self,h,size):
        rec=self._find(int(h))
        if rec is None: return None
        w=WaveScalar(float(size)); u=_usable_from_wave(w); requested=int(w.classical)
        rows=[(row[0],float(u),float(requested),row[3]) if row[0]==rec[0] else row for row in self._rows()]
        self._sync(rows); return int(h)
    def aligned_alloc(self,alignment,size):
        a=int(WaveScalar(float(alignment)).classical)
        if a<8 or a&(a-1): raise ValueError("alignment must be a power of two >= 8")
        return self.malloc(size)
    def allocation_usable(self,h):
        rec=self._find(int(h)); return int(rec[1]) if rec else None
    def stats(self):
        rows=self._rows()
        allocated=int(ResidentArray([row[1] for row in rows]).sum())
        live=int(WaveScalar(float(len(rows))).classical)
        return {"allocated":allocated,"live":live}
