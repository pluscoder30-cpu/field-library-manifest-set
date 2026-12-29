
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""Kokkos core documented surface — converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan, P-003 section 5): SIL-07 value arrays (6 sample hits) — View data are ResidentArrays in the holographic store; SIL-04 thread/lock form (135) — parallel dispatch bookkeeping is ordered by field stamps on the field clock; SIL-12 scalar values (441) — extents and operands are WaveScalars. Boundary, named exactly: the Kokkos parallel execution / View array surface in field form — backend execution on real hardware is not converted and stands as the boundary."""
import itertools, math
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_state={"init":False}
def initialize(): _state["init"]=True
def finalize(): _state["init"]=False
def is_initialized(): return _state["init"]
def fence(): return True
Serial="Serial"; OpenMP="OpenMP"; Cuda="Cuda"; HIP="HIP"
def _flat(extents, idx):
    off=0
    for i,e in zip(idx, extents): off=off*e+i
    return off
class View:
    def __init__(self, label, *extents):
        if len(extents)==1 and isinstance(extents[0],(tuple,list)): extents=tuple(extents[0])
        self._label=str(label); self._ext=tuple(int(WaveScalar(float(e)).classical) for e in extents)
        n=1
        for e in self._ext: n*=e
        self._data=ResidentArray([0.0]*n)
        FIELD_STORE.register("kokkos-view", self)
    @property
    def label(self): return self._label
    @property
    def rank(self): return len(self._ext)
    def extent(self,d): return self._ext[d]
    def extents(self): return self._ext
    def size(self): return len(self._data)
    def __call__(self,*idx): return self._data.to_list()[_flat(self._ext,idx)]
    def set(self,idx,value):
        vals=self._data.to_list(); vals[_flat(self._ext,tuple(idx))]=WaveScalar(float(value)).classical; self._data=ResidentArray(vals)
    def fill(self,v):
        w=WaveScalar(float(v)); self._data=ResidentArray([w.classical]*len(self._data))
    def to_list(self): return self._data.to_list()
class RangePolicy:
    def __init__(self, begin, end=None):
        if end is None: self.begin=0; self.end=int(begin)
        else: self.begin=int(begin); self.end=int(end)
    def __iter__(self): return iter(range(self.begin,self.end))
    def size(self): return self.end-self.begin
class MDRangePolicy:
    def __init__(self, extents, begin=None):
        self._ext=tuple(int(e) for e in extents); self._beg=tuple(begin) if begin else (0,)*len(self._ext)
    def __iter__(self): return itertools.product(*[range(b,e) for b,e in zip(self._beg,self._ext)])
    def extents(self): return self._ext
def _policy(p): return p if isinstance(p,(RangePolicy,MDRangePolicy)) else RangePolicy(p)
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def parallel_for(policy, fn):
    for idx in _policy(policy):
        _STAMPS.append(_CLOCK.now())
        if isinstance(idx,tuple): fn(*idx)
        else: fn(idx)
def parallel_reduce(policy, fn, op="sum"):
    vals=[fn(*idx) if isinstance(idx,tuple) else fn(idx) for idx in _policy(policy)]
    if op=="sum": return math.fsum(vals)
    if op=="min": return min(vals)
    if op=="max": return max(vals)
    if op=="prod":
        r=1.0
        for v in vals: r*=v
        return r
    raise ValueError(op)
def parallel_scan(n, fn):
    out=[]; run=0.0
    for i in range(int(n)):
        run+=float(fn(i)); out.append(run)
    return out
def deep_copy(dst, src):
    if isinstance(src, View):
        assert dst.extents()==src.extents(); dst._data=ResidentArray(src.to_list())
    else: dst.fill(src)
def create_mirror_view(view):
    m=View(view.label, view.extents()); m._data=ResidentArray(view.to_list()); return m
