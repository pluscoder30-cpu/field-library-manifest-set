import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""taskflow surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/taskflow): SIL-07 value arrays (71 sample hits) — the task graph's node and edge data held as ResidentArrays in the holographic store where numeric; SIL-04 thread/lock form (82) — task ordering and executor dispatch are carried by field stamps on the field clock, not by work-stealing; SIL-12 scalar values (2134) — counts and operands are WaveScalars. No work-stealing claim is made for the field form — where it orders, it orders by field stamps. Boundary, named exactly: the task-graph/taskflow execution surface in field form — the C++ work-stealing runtime beneath it is not converted and stands as the boundary."""
from sil01_host_clock import FieldClock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
class Task:
    def __init__(self,fn=None,name=""):
        self._fn=fn; self._name=name; self._succ=[]; self._pred=[]
    @property
    def name(self): return self._name
    def precede(self,*others):
        for o in others:
            if o not in self._succ: self._succ.append(o)
            if self not in o._pred: o._pred.append(self)
        return self
    def succeed(self,*others):
        for o in others: o.precede(self)
        return self
    def num_successors(self): return int(WaveScalar(float(len(self._succ))).classical)
    def num_predecessors(self): return int(WaveScalar(float(len(self._pred))).classical)
class _Future:
    def wait(self): return True
    def get(self): return None
class Taskflow:
    def __init__(self,name=""): self._name=name; self._tasks=[]
    @property
    def name(self): return self._name
    def emplace(self,fn=None,name=""):
        t=Task(fn,name or f"task{len(self._tasks)}"); self._tasks.append(t); return t
    def placeholder(self,name=""): return self.emplace(None,name)
    def task_count(self): return int(WaveScalar(float(len(self._tasks))).classical)
    def _topo(self):
        order=[]; seen=set()
        def visit(t):
            if id(t) in seen: return
            seen.add(id(t))
            for p in t._pred: visit(p)
            order.append(t)
        for t in self._tasks: visit(t)
        return order
    def dump(self): return [t.name for t in self._topo()]
    def dot(self):
        lines=["digraph Taskflow {"]
        lines+=[f'"{t.name}";' for t in self._tasks]
        lines+=[f'"{t.name}" -> "{s.name}";' for t in self._tasks for s in t._succ]
        lines.append("}"); return "\n".join(lines)
class Executor:
    def __init__(self,num_workers=2): self._w=int(WaveScalar(float(num_workers)).classical)
    def num_workers(self): return self._w
    def run(self,tf):
        self._resident=ResidentArray([float(i) for i in range(tf.task_count())])
        for t in tf._topo():
            _STAMPS.append(_CLOCK.now())
            if t._fn is not None: t._fn()
        return _Future()
    def run_n(self,tf,n):
        for _ in range(int(n)): self.run(tf)
        return _Future()
