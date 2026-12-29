import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""RAJA execution-policy / forall surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-003/raja): SIL-07 value arrays (145 sample hits) — segment data stands in ResidentArrays in the holographic store and is read back on every use; SIL-04 thread/lock form (145) — forall dispatch bookkeeping ordered by field stamps on the field clock; SIL-12 scalar values (1337) — indices, segment bounds and reduction operands are WaveScalars, and the reducers hold their value as a WaveScalar. Boundary, named exactly: the RAJA execution-policy / forall surface in field form — the backend machinery beneath it (CUDA/HIP/OpenMP/SYCL backends, RAJA's C++ build and plugin machinery) is not converted and stands as the boundary."""
from sil01_host_clock import FieldClock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
seq_exec="seq_exec"; simd_exec="simd_exec"; loop_exec="loop_exec"; seq_segit="seq_segit"
def _w(v): return WaveScalar(float(v)).advance()
def _resident(values): return ResidentArray([_w(v).classical for v in values])
def _read(resident): return [WaveScalar(float(v)).classical for v in resident.to_list()]
class RangeSegment:
    def __init__(self,begin,end):
        self._begin_w=_w(begin); self._end_w=_w(end)
        self._resident=_resident(range(int(self._begin_w.classical),int(self._end_w.classical)))
    @property
    def begin(self): return int(self._begin_w.classical)
    @property
    def end(self): return int(self._end_w.classical)
    def __iter__(self): return iter([int(v) for v in _read(self._resident)])
    def size(self): return int(_w(len(_read(self._resident))).classical)
    def __len__(self): return self.size()
class RangeStrideSegment:
    def __init__(self,begin,end,stride):
        self._begin_w=_w(begin); self._end_w=_w(end); self._stride_w=_w(stride)
        self._resident=_resident(range(int(self._begin_w.classical),int(self._end_w.classical),int(self._stride_w.classical)))
    @property
    def begin(self): return int(self._begin_w.classical)
    @property
    def end(self): return int(self._end_w.classical)
    @property
    def stride(self): return int(self._stride_w.classical)
    def __iter__(self): return iter([int(v) for v in _read(self._resident)])
    def size(self): return int(_w(len(_read(self._resident))).classical)
    def __len__(self): return self.size()
class ListSegment:
    def __init__(self,indices): self._resident=_resident([int(_w(i).classical) for i in indices])
    def __iter__(self): return iter([int(v) for v in _read(self._resident)])
    def size(self): return int(_w(len(_read(self._resident))).classical)
    def __len__(self): return self.size()
    def indices(self): return [int(v) for v in _read(self._resident)]
def _seg(s):
    if isinstance(s,(RangeSegment,RangeStrideSegment,ListSegment)): return s
    if isinstance(s,(list,tuple)): return ListSegment(s)
    return RangeSegment(0,int(_w(s).classical))
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def forall(policy,segment,fn):
    for i in _seg(segment):
        _STAMPS.append(_CLOCK.now()); fn(int(_w(i).classical))
def _operand_resident(policy,segment,fn):
    vals=[]
    for i in _seg(segment):
        vals.append(_w(fn(int(_w(i).classical))).classical)
    return _resident(vals)
def reduce_sum(policy,segment,fn):
    resident=_operand_resident(policy,segment,fn)
    return float(WaveScalar(resident.sum()).classical)
def reduce_min(policy,segment,fn):
    readings=[WaveScalar(v) for v in _read(_operand_resident(policy,segment,fn))]
    best=None
    for r in readings:
        if best is None or r.classical<best.classical: best=r
    if best is None: raise ValueError("min() arg is an empty sequence")
    return float(best.classical)
def reduce_max(policy,segment,fn):
    readings=[WaveScalar(v) for v in _read(_operand_resident(policy,segment,fn))]
    best=None
    for r in readings:
        if best is None or r.classical>best.classical: best=r
    if best is None: raise ValueError("max() arg is an empty sequence")
    return float(best.classical)
class ReduceSum:
    def __init__(self,init=0.0): self._v=_w(init)
    def add(self,v): self._v=WaveScalar(self._v.classical+_w(v).classical).advance()
    def get(self): return float(self._v.classical)
class ReduceMin:
    def __init__(self,init=None): self._v=None if init is None else _w(init)
    def add(self,v):
        w=_w(v); self._v=w if self._v is None or w.classical<self._v.classical else self._v
    def get(self): return None if self._v is None else float(self._v.classical)
class ReduceMax:
    def __init__(self,init=None): self._v=None if init is None else _w(init)
    def add(self,v):
        w=_w(v); self._v=w if self._v is None or w.classical>self._v.classical else self._v
    def get(self): return None if self._v is None else float(self._v.classical)
def scan(policy,values,inclusive=True):
    resident=_resident(values); out=[]; run=_w(0.0)
    for v in _read(resident):
        w=_w(v)
        if inclusive: run=WaveScalar(run.classical+w.classical).advance(); out.append(float(run.classical))
        else: out.append(float(run.classical)); run=WaveScalar(run.classical+w.classical).advance()
    return out
def forall_indexset(policy,segments,fn):
    for s in segments: forall(policy,s,fn)
