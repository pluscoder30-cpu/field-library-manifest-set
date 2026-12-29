import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
camera-calibration converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""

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
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def image_count(found):
    _run_stamp(); return _count(found)
def corner_count(rows,cols):
    _run_stamp(); return _wi(_wi(rows)*_wi(cols))
def total_corners(corner_counts):
    _run_stamp(); return _sum(corner_counts)
def max_corners(corner_counts):
    _run_stamp(); return _max(corner_counts) if _flag(_count(corner_counts)>0) else _wi(0)
def min_corners(corner_counts):
    _run_stamp(); return _min(corner_counts) if _flag(_count(corner_counts)>0) else _wi(0)
def total_object_points(point_counts):
    _run_stamp(); return _sum(point_counts)
def found_count(found):
    _run_stamp(); return _count([v for v in found if _flag(_cmp(_wi(v),0)==1)])
def total_reprojection_error(errors):
    _run_stamp(); return _sum(errors)
def max_reprojection_error(errors):
    _run_stamp(); return _max(errors) if _flag(_count(errors)>0) else _wi(0)
def min_reprojection_error(errors):
    _run_stamp(); return _min(errors) if _flag(_count(errors)>0) else _wi(0)
def count_over_error(errors,limit):
    _run_stamp(); return _count([v for v in errors if _flag(_cmp(_wi(v),_wi(limit))==1)])
def first_over_error(errors,limit):
    _run_stamp()
    for i in range(_count(errors)):
        if _flag(_cmp(_wi(errors[i]),_wi(limit))==1): return _wi(i)
    return _wi(-1)
def mean_error_index(total_error,count):
    _run_stamp(); return _div(_wi(total_error),_wi(count)) if _flag(_cmp(_wi(count),0)==1) else _wi(0)
def total_mean_error(totals,counts):
    _run_stamp(); parts=[]
    for i in range(_count(totals)):
        parts.append(_div(_wi(totals[i]),_wi(counts[i])))
    return _sum(parts)
def is_sufficient(found_value):
    _run_stamp(); return _flag(_cmp(_wi(found_value),10)!=-1)
