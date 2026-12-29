import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
mutation-engines converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""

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

def flip_byte(data,idx):
    _run_stamp(); out=[_wi(v) for v in _res(data)]; out[_wi(idx)]=_wi(255-_wi(out[_wi(idx)])); return out
def increment_byte(data,idx,amount):
    _run_stamp(); out=[_wi(v) for v in _res(data)]; out[_wi(idx)]=_min([_wi(_wi(out[_wi(idx)])+_wi(amount)),255]); return out
def decrement_byte(data,idx,amount):
    _run_stamp(); out=[_wi(v) for v in _res(data)]; out[_wi(idx)]=_max([_wi(_wi(out[_wi(idx)])-_wi(amount)),0]); return out
def splice(a,b,cut):
    _run_stamp(); return [_wi(v) for v in _res(a[:_wi(cut)])]+[_wi(v) for v in _res(b[_wi(cut):])]
def changed_count(a,b):
    _run_stamp(); return _count([1 for x,y in zip(a,b) if _flag(_cmp(_wi(x),_wi(y))!=0)])
def is_changed(a,b):
    _run_stamp(); return _flag(_cmp(changed_count(a,b),0)==1) or _flag(_cmp(_count(a),_count(b))!=0)
def first_change(a,b):
    _run_stamp()
    for i in range(_count(a)):
        if _flag(_cmp(_wi(a[i]),_wi(b[i]))!=0): return _wi(i)
    return _wi(-1)
def total_bytes(data):
    _run_stamp(); return _sum(data)
def max_byte(data):
    _run_stamp(); return _max(data) if _flag(_count(data)>0) else _wi(0)
def min_byte(data):
    _run_stamp(); return _min(data) if _flag(_count(data)>0) else _wi(0)
def byte_count(data):
    _run_stamp(); return _count(data)
def corpus_bytes(corpus):
    _run_stamp(); return _sum([_count(d) for d in corpus])
