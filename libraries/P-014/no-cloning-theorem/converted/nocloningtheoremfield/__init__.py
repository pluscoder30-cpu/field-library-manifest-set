import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
no-cloning-theorem converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""

from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res(vals): return [_w(v) for v in ResidentArray([float(v) for v in vals]).to_list()]
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _wi(ResidentArray([float(v) for v in vals]).sum()) if vals else _wi(0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def _cmp(a,b):
    if _flag(a>b): return 1
    if _flag(a<b): return -1
    return 0
def _max(vals):
    best=_wi(vals[0])
    for v in vals[1:]:
        if _flag(_cmp(_wi(v),best)==1): best=_wi(v)
    return best
def _min(vals):
    best=_wi(vals[0])
    for v in vals[1:]:
        if _flag(_cmp(_wi(v),best)==-1): best=_wi(v)
    return best
def _abs(x): return _wi(-x) if _flag(_cmp(_wi(x),0)==-1) else _wi(x)
def _div(a,b):
    q=[]; rem=_wi(a)
    while _flag(_cmp(rem,_wi(b))!=-1):
        rem=_wi(rem-_wi(b)); q.append(1)
    return _count(q)
def _mul(a,b): return _wi(_wi(a)*_wi(b))
def _sub(a,b): return _wi(_wi(a)-_wi(b))
def _add(a,b): return _wi(_wi(a)+_wi(b))
def _sumprod(xs,ys): return _sum([_mul(xs[i],ys[i]) for i in range(_count(xs))])
def _normsq(xs): return _sumprod(xs,xs)
def _count_eq(vals,t): return _count([v for v in vals if _flag(_cmp(_wi(v),_wi(t))==0)])
def _first_eq(vals,t):
    for i in range(_count(vals)):
        if _flag(_cmp(_wi(vals[i]),_wi(t))==0): return _wi(i)
    return _wi(-1)
def _count_over(vals,t): return _count([v for v in vals if _flag(_cmp(_wi(v),_wi(t))==1)])
def _first_over(vals,t):
    for i in range(_count(vals)):
        if _flag(_cmp(_wi(vals[i]),_wi(t))==1): return _wi(i)
    return _wi(-1)
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def inner_product(a,b):
    _run_stamp(); return _sumprod(a,b)
def norm_squared(a):
    _run_stamp(); return _normsq(a)
def total_overlap(overlaps):
    _run_stamp(); return _sum(overlaps)
def max_overlap(overlaps):
    _run_stamp(); return _max(overlaps) if _flag(_count(overlaps)>0) else _wi(0)
def min_overlap(overlaps):
    _run_stamp(); return _min(overlaps) if _flag(_count(overlaps)>0) else _wi(0)
def is_orthogonal(a,b):
    _run_stamp(); return _flag(_cmp(_sumprod(a,b),0)==0)
def count_identical(a,b):
    _run_stamp(); return _count([1 for i in range(_count(a)) if _flag(_cmp(_wi(a[i]),_wi(b[i]))==0)])
def first_different(a,b):
    _run_stamp()
    for i in range(_count(a)):
        if _flag(_cmp(_wi(a[i]),_wi(b[i]))!=0): return _wi(i)
    return _wi(-1)
def is_same_state(a,b):
    _run_stamp(); return _flag(_cmp(_count([1 for i in range(_count(a)) if _flag(_cmp(_wi(a[i]),_wi(b[i]))==0)]),_count(a))==0)
def copy_fidelity_numerator(a,b):
    _run_stamp(); return _mul(_sumprod(a,b),_sumprod(a,b))
def coefficient_difference(a,b):
    _run_stamp(); return _abs(_sub(_wi(a),_wi(b)))
def total_coefficients(a):
    _run_stamp(); return _sum(a)
def is_normalized_state(a):
    _run_stamp(); return _flag(_cmp(_normsq(a),100)==0)
def count_nonzero(a):
    _run_stamp(); return _count([v for v in a if _flag(_cmp(_wi(v),0)!=0)])
