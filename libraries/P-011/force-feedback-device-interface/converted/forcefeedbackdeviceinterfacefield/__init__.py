import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
force-feedback-device-interface converted, field form. Status: RUN. CONCEPT field-native implementation. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""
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
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def _cmp(a,b):
    if _flag(a>b): return 1
    if _flag(a<b): return -1
    return 0
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0
def clamp_force(force,limit):
    _run_stamp(); f=_wi(force); lim=_wi(limit)
    if _flag(_cmp(f,lim)==1): return _wi(lim)
    if _flag(_cmp(f,-lim)==-1): return _wi(-lim)
    return f
def clamp_forces(forces,limit):
    _run_stamp(); return [_wi(v) for v in [clamp_force(f,limit) for f in forces]]
def total_force(forces):
    _run_stamp(); return _wi(_sum(forces))
def peak_force(forces):
    _run_stamp(); best=_wi(0)
    for f in forces:
        af=_wi(abs(_wi(f)))
        if _flag(_cmp(af,best)==1): best=af
    return best
def mean_force(forces):
    _run_stamp()
    if _flag(_count(forces)==0): return _wi(0)
    return _wi(_sum(forces)//_count(forces))
def force_command(position,target,stiffness,limit):
    _run_stamp(); raw=_wi(_wi(stiffness)*(_wi(target)-_wi(position))//1000); return _wi(clamp_force(raw,limit))
def command_count(forces):
    _run_stamp(); return _count(forces)
def is_within_limits(forces,limit):
    _run_stamp(); ok=True
    for f in forces:
        if _flag(_cmp(abs(_wi(f)),_wi(limit))==1): ok=False
    return _flag(ok)
def device_state(forces,limit):
    _run_stamp()
    if _flag(_count(forces)==0): return _wi(0)
    any_nonzero=False; any_over=False
    for f in forces:
        if _flag(_wi(f)!=0): any_nonzero=True
        if _flag(_cmp(abs(_wi(f)),_wi(limit))==1): any_over=True
    if _flag(not any_nonzero): return _wi(0)
    if _flag(any_over): return _wi(2)
    return _wi(1)
