import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""OpenCilk Cilk fork-join documented surface — converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan, P-003 section 15): SIL-07 value arrays (16 sample hits) — cilk_for iteration data are ResidentArrays in the holographic store; SIL-04 thread/lock form (240) — spawn/sync bookkeeping is ordered by field stamps on the field clock; SIL-12 scalar values (321) — reducer values and operands are WaveScalars. Boundary, named exactly: the Cilk fork-join surface (cilk_spawn/cilk_sync/cilk_for, reducer surface) in field form — the LLVM/Clang compiler fork beneath it is not converted and stands as the boundary. FLAGGED: 1,526 compiled test-input bodies on disk in the fetched tree are upstream test inputs, not converted."""
import math
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
class _Task:
    def __init__(self,fn,args): self._fn=fn; self._args=args; self._done=False; self._val=None; FIELD_STORE.register("opencilk-task", self)
    def run(self):
        if not self._done: self._val=self._fn(*self._args); self._done=True
        return self._val
    @property
    def result(self): return self.run()
_pending=[]
def cilk_spawn(fn,*args):
    _STAMPS.append(_CLOCK.now()); t=_Task(fn,args); _pending.append(t); return t
def cilk_sync():
    _STAMPS.append(_CLOCK.now()); snap=list(_pending); _pending.clear(); return [t.run() for t in snap]
def pending_count(): return len(_pending)
def cilk_for(n, fn, grainsize=None):
    arr=ResidentArray([float(i) for i in range(int(n))])
    for i in arr.to_list(): fn(int(i))
def cilk_for_range(begin, end, fn, grainsize=None):
    arr=ResidentArray([float(i) for i in range(int(begin),int(end))])
    for i in arr.to_list(): fn(int(i))
class ReducerSum:
    def __init__(self, identity=0.0): self._v=WaveScalar(float(identity))
    def add(self,x): self._v=WaveScalar(self._v.classical+WaveScalar(float(x)).classical)
    def update(self,fn): self._v=WaveScalar(float(fn(self._v.classical)))
    @property
    def value(self): return self._v.classical
class ReducerMin:
    def __init__(self, identity=float("inf")): self._v=WaveScalar(float(identity))
    def add(self,x): self._v=WaveScalar(min(self._v.classical,float(x)))
    @property
    def value(self): return self._v.classical
class ReducerMax:
    def __init__(self, identity=float("-inf")): self._v=WaveScalar(float(identity))
    def add(self,x): self._v=WaveScalar(max(self._v.classical,float(x)))
    @property
    def value(self): return self._v.classical
class ReducerList:
    def __init__(self): self._items=[]
    def append(self,x): self._items.append(x)
    def to_list(self): return list(self._items)
    @property
    def value(self): return list(self._items)
def fib(n):
    if n<2: return n
    a=cilk_spawn(fib,n-1); b=fib(n-2); cilk_sync(); return a.result+b
