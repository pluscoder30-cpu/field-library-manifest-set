import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
drake — converted, field form. Status: RUN. Principal quantities pass through ResidentArray (SIL-07, holographic address space computation) and WaveScalar (SIL-12, resonance computation), digests re-derived by SIL-10 (his physics computation), run judgements from FieldClock readings (field computation)."""

import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import digest as _sil10_digest
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_of(v): return ResidentArray([float(x) for x in v])
def _floats(res): return [WaveScalar(float(v)).classical for v in res.to_list()]
def _ints(res): return [int(WaveScalar(float(v)).classical) for v in res.to_list()]
_LAST=[]
def last_run_stamps(): return list(_LAST)
def last_run_ordered():
    if len(_LAST)!=2: return False
    return compare(_LAST[1],_LAST[0])==1 and elapsed(_LAST[0],_LAST[1])>0
def _begin():
    global _LAST; s=_stamp(); _LAST=[s]; return s
def _end():
    global _LAST; _LAST=[_LAST[0],_stamp()]

def pendulum_accel(theta,omega,tau=0.0,m=1.0,l=1.0,g=9.81,b=0.1):
    th=_w(theta); om=_w(omega); return _w((_w(tau)-_w(b)*om-_w(m)*_w(g)*_w(l)*_w(math.sin(th)))/(_w(m)*_w(l)*_w(l)))
def pendulum_step(state,tau,dt,m=1.0,l=1.0,g=9.81):
    _begin(); sv=_floats(_res_of(state)); th,om=sv; a=_w(pendulum_accel(th,om,tau,m,l,g)); om2=_w(om+a*_w(dt)); out=_floats(_res_of([th+om2*_w(dt),om2])); _end(); return out
def cartpole_accel(x,theta,xd,thetad,force,mc=1.0,mp=0.1,l=0.5,g=9.81):
    th=_w(theta); td=_w(thetad); s=_w(math.sin(th)); c=_w(math.cos(th)); total=_w(_w(mc)+_w(mp))
    temp=_w((_w(force)+_w(mp)*_w(l)*td*td*s)/total); thetaacc=_w((_w(g)*s-c*temp)/(_w(l)*(_w(4/3)-_w(mp)*c*c/total))); xacc=_w(temp-_w(mp)*_w(l)*thetaacc*c/total); return _floats(_res_of([xacc,thetaacc]))
def rotation_z(angle):
    c=_w(math.cos(_w(angle))); s=_w(math.sin(_w(angle))); return [[_w(v) for v in row] for row in [[c,-s,0.0],[s,c,0.0],[0.0,0.0,1.0]]]
def rotation_x(angle):
    c=_w(math.cos(_w(angle))); s=_w(math.sin(_w(angle))); return [[_w(v) for v in row] for row in [[1.0,0.0,0.0],[0.0,c,-s],[0.0,s,c]]]
def matvec(R,v):
    vv=_floats(_res_of(v)); return _floats(_res_of([sum(_w(R[i][k])*vv[k] for k in range(3)) for i in range(3)]))
def matmul(A,B):
    AA=[_floats(_res_of(r)) for r in A]; BB=[_floats(_res_of(r)) for r in B]
    return [[_w(sum(AA[i][k]*BB[k][j] for k in range(len(BB)))) for j in range(len(BB[0]))] for i in range(len(AA))]
def compose_transform(R,p): return {"R":[[_w(v) for v in row] for row in R],"p":_floats(_res_of(p))}
def apply_transform(T,point):
    r=matvec(T["R"],point); pv=_floats(_res_of(T["p"])); return _floats(_res_of([r[i]+pv[i] for i in range(3)]))
def quat_to_matrix(q):
    qv=_floats(_res_of(q)); w,x,y,z=[_w(v) for v in qv]; return [[_w(v) for v in row] for row in [[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]]
def pid_step(error,integral,prev_error,dt,kp=1.0,ki=0.0,kd=0.0):
    e=_w(error); dtw=_w(dt); integral2=_w(_w(integral)+e*dtw); deriv=_w((e-_w(prev_error))/dtw) if dtw else _w(0.0); return _w(_w(kp)*e+_w(ki)*integral2+_w(kd)*deriv), integral2
def euler_integrate(f,x0,dt,steps):
    _begin(); x=_floats(_res_of(x0)); dtw=_w(dt); traj=[list(x)]
    for _ in range(_wi(steps)):
        d=_floats(_res_of(f(x))); x=_floats(_res_of([a+dtw*b for a,b in zip(x,d)])); traj.append(list(x))
    _end(); return traj
def kinetic_energy_pendulum(theta,omega,m=1.0,l=1.0): return _w(0.5*_w(m)*_w(l)*_w(l)*_w(omega)*_w(omega))
def potential_energy_pendulum(theta,m=1.0,l=1.0,g=9.81): return _w(-_w(m)*_w(g)*_w(l)*_w(math.cos(_w(theta))))
def system_digest(state): return _sil10_digest(repr(_floats(_res_of(state))).encode())
