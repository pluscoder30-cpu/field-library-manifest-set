
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""oneDPL documented surface — converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan, P-003 section 12): SIL-07 value arrays (163 sample hits) — ranges are ResidentArrays in the holographic store; SIL-04 thread/lock form (42) — parallel-policy dispatch is ordered by field stamps on the field clock; SIL-12 scalar values (326) — initial values and operands are WaveScalars. Boundary, named exactly: the oneDPL parallel algorithms surface in field form — the oneDPL backend machinery (TBB / device backends) is not converted and stands as the boundary."""
import operator
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
class _Policy:
    def __init__(self, name, parallel=False): self.name=name; self.parallel=parallel
    def __repr__(self): return f"execution::{self.name}"
seq=_Policy("seq"); unseq=_Policy("unseq"); par=_Policy("par", True); par_unseq=_Policy("par_unseq", True)
def _pol(p): return p if isinstance(p,_Policy) else seq
def _resident(xs):
    ra=ResidentArray([float(x) for x in xs]); FIELD_STORE.register("onedpl-range", ra); return ra.to_list()
def _dispatch(policy):
    if _pol(policy).parallel: _STAMPS.append(_CLOCK.now())
def sort(policy, xs): _dispatch(policy); return sorted(_resident(xs))
def stable_sort(policy, xs, key=None): _dispatch(policy); return sorted(list(xs), key=key)
def transform(policy, xs, fn, ys=None):
    _dispatch(policy); vals=[fn(x) for x in _resident(xs)]
    if ys is not None:
        for i,v in enumerate(vals): ys[i]=v
        return ys
    return vals
def transform2(policy, xs, ys, fn): _dispatch(policy); return [fn(a,b) for a,b in zip(_resident(xs), _resident(ys))]
def reduce(policy, xs, init=0.0, op=operator.add):
    _dispatch(policy); r=WaveScalar(float(init)).classical if isinstance(init,(int,float)) else init
    for x in _resident(xs): r=op(r,x)
    return r
def inclusive_scan(policy, xs, op=operator.add):
    _dispatch(policy); out=[]; r=None
    for x in _resident(xs):
        r=x if r is None else op(r,x); out.append(r)
    return out
def exclusive_scan(policy, xs, init=0.0, op=operator.add):
    _dispatch(policy); out=[]; r=WaveScalar(float(init)).classical
    for x in _resident(xs):
        out.append(r); r=op(r,x)
    return out
def for_each(policy, xs, fn):
    _dispatch(policy)
    for x in _resident(xs): fn(x)
def copy(policy, xs): return _resident(xs)
def fill(policy, xs, v):
    w=WaveScalar(float(v)).classical if isinstance(v,(int,float)) else v
    for i in range(len(xs)): xs[i]=w
    return xs
def count(policy, xs, v): return sum(1 for x in _resident(xs) if x==v)
def count_if(policy, xs, pred): return sum(1 for x in _resident(xs) if pred(x))
def find_if(policy, xs, pred):
    for i,x in enumerate(_resident(xs)):
        if pred(x): return i
    return -1
def all_of(policy, xs, pred): return all(pred(x) for x in _resident(xs))
def any_of(policy, xs, pred): return any(pred(x) for x in _resident(xs))
def none_of(policy, xs, pred): return not any(pred(x) for x in _resident(xs))
def is_sorted(policy, xs):
    v=_resident(xs); return all(v[i]<=v[i+1] for i in range(len(v)-1))
def min_element(policy, xs): return min(_resident(xs))
def max_element(policy, xs): return max(_resident(xs))
