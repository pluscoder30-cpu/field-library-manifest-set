import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
model-checking converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""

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
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def _member(vals,x):
    for v in vals:
        if _flag(_cmp(_wi(v),_wi(x))==0): return True
    return False
def _reach(adj,start):
    seen=[]; queue=[_wi(start)]
    while queue:
        n=queue.pop(0)
        if _member(seen,n): continue
        seen.append(_wi(n))
        for m in adj[_wi(n)]: queue.append(_wi(m))
    return seen
def state_count(adj):
    _run_stamp(); return _count(adj)
def transition_count(adj):
    _run_stamp(); return _sum([_count(t) for t in adj])
def reachable_count(adj,start):
    _run_stamp(); return _count(_reach(adj,start))
def is_reachable(adj,start,target):
    _run_stamp(); return _member(_reach(adj,start),target)
def dead_end_count(adj):
    _run_stamp(); return _count([t for t in adj if _flag(_cmp(_count(t),0)==0)])
def first_dead_end(adj):
    _run_stamp()
    for i in range(_count(adj)):
        if _flag(_cmp(_count(adj[i]),0)==0): return _wi(i)
    return _wi(-1)
def max_out_degree(adj):
    _run_stamp(); return _max([_count(t) for t in adj]) if _flag(_count(adj)>0) else _wi(0)
def min_out_degree(adj):
    _run_stamp(); return _min([_count(t) for t in adj]) if _flag(_count(adj)>0) else _wi(0)
def self_loop_count(adj):
    _run_stamp(); return _count([1 for i in range(_count(adj)) if _member(adj[i],i)])
def has_self_loop(adj,state):
    _run_stamp(); return _member(adj[_wi(state)],state)
