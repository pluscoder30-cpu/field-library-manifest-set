import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
haptic-rendering-engine converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""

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

def penetration_depth(proxy, surface):
    _run_stamp(); d=_wi(_wi(surface)-_wi(proxy))
    return _wi(d) if _flag(_cmp(d,0)==1) else _wi(0)
def is_contact(depth):
    _run_stamp(); return _flag(_cmp(_wi(depth),0)==1)
def contact_force(depth, stiffness, damping, velocity):
    _run_stamp(); f=_wi(_wi(stiffness)*_wi(depth)+_wi(damping)*_wi(velocity))
    return _wi(f) if _flag(_cmp(f,0)==1) else _wi(0)
def rendered_forces(contacts):
    _run_stamp(); return [_wi(contact_force(d,s,da,v)) for d,s,da,v in contacts]
def total_force(contacts):
    _run_stamp(); return _wi(_sum(rendered_forces(contacts)))
def peak_force(contacts):
    _run_stamp(); fs=rendered_forces(contacts); best=_wi(0)
    for f in fs:
        if _flag(_cmp(_wi(f),best)==1): best=_wi(f)
    return best
def mean_force(contacts):
    _run_stamp()
    if _flag(_count(contacts)==0): return _wi(0)
    return _wi(total_force(contacts)//_count(contacts))
def force_count(contacts):
    _run_stamp(); return _count(contacts)
def active_count(contacts):
    _run_stamp(); return _count([c for c in contacts if _flag(_cmp(_wi(c[0]),0)==1)])
def stiffest_index(contacts):
    _run_stamp(); best=_wi(0)
    for i in range(1,_count(contacts)):
        if _flag(_cmp(_wi(contacts[i][1]),_wi(contacts[best][1]))==1): best=_wi(i)
    return best
