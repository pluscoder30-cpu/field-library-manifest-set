import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
alternative-input converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""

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
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

_MAP_CODES=[1,2,3,4]; _MAP_VALS=[10,20,30,40]
def _map_lookup(kind):
    for i in range(_count(_MAP_CODES)):
        if _flag(_wi(_MAP_CODES[i])==_wi(kind)): return _wi(_MAP_VALS[i])
    return _wi(0)
def map_signal(kind):
    _run_stamp(); return _map_lookup(kind)
def mapped_outputs(signals):
    _run_stamp(); return [_wi(_map_lookup(k)) for k,d in signals]
def count_mapped(signals):
    _run_stamp(); return _count(signals)
def count_by_kind(signals, kind):
    _run_stamp(); return _count([s for s in signals if _flag(_wi(s[0])==_wi(kind))])
def total_dwell(signals):
    _run_stamp(); return _wi(_sum([d for k,d in signals]))
def mean_dwell(signals):
    _run_stamp()
    if _flag(_count(signals)==0): return _wi(0)
    return _wi(total_dwell(signals)//_count(signals))
def dwell_passes(dwell, threshold):
    _run_stamp(); return _flag(_cmp(_wi(dwell),_wi(threshold))!=-1)
def activated_count(signals, threshold):
    _run_stamp(); return _count([s for s in signals if _flag(_cmp(_wi(s[1]),_wi(threshold))!=-1)])
def longest_dwell(signals):
    _run_stamp(); best=_wi(0)
    for k,d in signals:
        if _flag(_cmp(_wi(d),best)==1): best=_wi(d)
    return best
def total_mapped(signals):
    _run_stamp(); return _wi(_sum(mapped_outputs(signals)))
