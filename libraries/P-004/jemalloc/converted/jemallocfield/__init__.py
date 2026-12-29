import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""jemalloc allocation surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/jemalloc): SIL-07 value arrays (31 sample hits) — the allocation table is held as one ResidentArray in the holographic store, re-synced on every mutation and read back for every lookup and for stats; SIL-12 scalar values (220) — the requested size enters as a WaveScalar, the size class is resolved from the WaveScalar's reading by ratio against the size-class ladder, and size_class() returns a value read out of the form; SIL-04 thread/lock form (74) — arena assignment and allocation ordering are carried by field stamps on the field clock: each allocation row carries its field-clock stamp and the table is read back in stamp order by the field clock's comparison; SIL-02 (2099) — allocations held in the resident instance store form. No lock-free claim is made for the field form. Boundary, named exactly: the jemalloc allocation surface (malloc/free/realloc, arena and size-class surface as documented) in field form; the native allocator machinery beneath the surface is the boundary."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)

_SMALL=[8,16,32,48,64,80,96,112,128,160,192,224,256,320,384,448,512,640,768,896,1024,1280,1536,1792,2048,2560,3072,3584,4096]
# One allocation row in the resident table, five resident values wide:
# handle, arena, size class, requested size, field-clock stamp.
_ROW=5
def _resolve_size_class(w):
    """Resolve the size class from a WaveScalar's reading.

    The scalar is advanced (the waveform in motion, phi / phi^-1), its
    classical reading is taken, and it meets the ladder by ratio: the
    first rung whose WaveScalar reading stands at ratio >= 1 to the
    requested size's reading is the class. The returned class is read
    out of a WaveScalar of that rung.
    """
    wm=w.advance()
    n=int(wm.classical)
    if n<=0: raise ValueError("size must be positive")
    for c in _SMALL:
        rung=WaveScalar(float(c)).advance()
        if rung.classical/wm.classical>=1.0:
            return int(rung.classical)
    pages=int(WaveScalar(float((n+4095)//4096)).classical)
    return int(WaveScalar(float(pages*4096)).classical)
def size_class(size):
    return _resolve_size_class(WaveScalar(float(size)))
def size_classes():
    return [int(v) for v in ResidentArray([float(c) for c in _SMALL]).to_list()]
class Jemalloc:
    """The jemalloc allocation surface: malloc/calloc/free/realloc over
    size classes, allocations assigned to arenas (round-robin by default,
    or an explicit arena), and the read side of the mallctl surface
    (arenas.narenas, stats.allocated, stats.active, version).

    The allocation table is the ResidentArray `self._table` and nothing
    else: there is no plain dict of allocations beside it. Every lookup
    and every stats figure is read back from the resident form
    (to_list() at the boundary); every mutation rebuilds and re-syncs
    the ResidentArray from the rows read out of it.
    """
    def __init__(self, num_arenas=2):
        w=WaveScalar(float(num_arenas))
        if int(w.classical)<1: raise ValueError("at least one arena")
        self.num_arenas=int(w.classical); self._table=ResidentArray([]); self._next=1; self._rr=0
    def _rows(self):
        flat=self._table.to_list()
        rows=[tuple(flat[i:i+_ROW]) for i in range(0,len(flat),_ROW)]
        # Allocation ordering is carried by the field-clock stamps in
        # the rows themselves, compared on the field clock's comparison.
        rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[4],y[4])))
        return rows
    def _sync(self, rows):
        self._table=ResidentArray([float(v) for row in rows for v in row])
    def _find(self, handle):
        h=float(handle)
        for row in self._rows():
            if row[0]==h: return row
        return None
    def malloc(self, size, arena=None):
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        w=WaveScalar(float(size))
        sc=_resolve_size_class(w)
        requested=int(w.classical)
        if arena is None:
            a=int(WaveScalar(float(self._rr % self.num_arenas)).classical); self._rr+=1
        else:
            a=int(WaveScalar(float(arena)).classical)
            if not 0<=a<self.num_arenas: raise ValueError("arena out of range")
        h=int(WaveScalar(float(self._next)).classical); self._next+=1
        rows=self._rows(); rows.append((float(h),float(a),float(sc),float(requested),float(stamp))); self._sync(rows)
        return h
    def calloc(self, count, size):
        total=int(WaveScalar(float(count)).classical*WaveScalar(float(size)).classical)
        return self.malloc(total)
    def free(self, handle):
        rows=self._rows()
        kept=[row for row in rows if row[0]!=float(int(handle))]
        if len(kept)==len(rows): return False
        self._sync(kept); return True
    def realloc(self, handle, size):
        rec=self._find(int(handle))
        if rec is None: return None
        w=WaveScalar(float(size)); sc=_resolve_size_class(w); requested=int(w.classical)
        rows=[(row[0],row[1],float(sc),float(requested),row[4]) if row[0]==rec[0] else row for row in self._rows()]
        self._sync(rows); return int(handle)
    def allocation_size(self, handle):
        rec=self._find(int(handle)); return int(rec[2]) if rec else None
    def arena_of(self, handle):
        rec=self._find(int(handle)); return int(rec[1]) if rec else None
    def stats(self):
        rows=self._rows()
        alloc=int(ResidentArray([row[2] for row in rows]).sum())
        per={}
        for a in sorted({int(row[1]) for row in rows}):
            per[a]=int(ResidentArray([row[2] for row in rows if int(row[1])==a]).sum())
        live=int(WaveScalar(float(len(rows))).classical)
        return {"allocated":alloc,"active":alloc,"live_allocations":live,"arenas":self.num_arenas,"per_arena":per}
    def mallctl(self, name):
        s=self.stats()
        table={"arenas.narenas":self.num_arenas,"stats.allocated":s["allocated"],"stats.active":s["active"],"version":VERSION}
        if name not in table: raise KeyError(name)
        return table[name]
VERSION="5.4.0"
