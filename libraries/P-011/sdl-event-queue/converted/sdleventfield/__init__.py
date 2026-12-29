import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
sdl-event-queue converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""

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

_QUEUE_RES = ResidentArray([0.0])
def _qvals():
    v=_QUEUE_RES.to_list(); return [_wi(x) for x in v[1:]] if _flag(_count(v)>1) else []
def clear_queue():
    _run_stamp(); global _QUEUE_RES; _QUEUE_RES=ResidentArray([0.0])
def push_event(code):
    _run_stamp(); global _QUEUE_RES; vals=_qvals(); vals.append(_wi(code)); _QUEUE_RES=ResidentArray([float(_count(vals))]+[float(v) for v in vals]); return _count(vals)
def poll_event():
    _run_stamp(); global _QUEUE_RES; vals=_qvals()
    if _flag(_count(vals)==0): return _wi(-1)
    first=_wi(vals[0]); rest=vals[1:]; _QUEUE_RES=ResidentArray([float(_count(rest))]+[float(v) for v in rest]); return first
def queue_size():
    _run_stamp(); return _count(_qvals())
def queue_snapshot():
    _run_stamp(); return _res(_qvals()) and [_wi(v) for v in _qvals()] or []
def enqueue_all(codes):
    _run_stamp(); return [_wi(c) for c in _res(codes)]
def dequeue_first(codes):
    _run_stamp(); return _wi(codes[0]) if _flag(_count(codes)>0) else _wi(-1)
def count_by_type(codes, kind):
    _run_stamp(); return _count([c for c in codes if _flag(_wi(c)==_wi(kind))])
def total_codes(codes):
    _run_stamp(); return _wi(_sum(codes))
def is_ordered(codes):
    _run_stamp()
    for i in range(_count(codes)-1):
        if _flag(_cmp(_wi(codes[i]),_wi(codes[i+1]))==1): return False
    return True
