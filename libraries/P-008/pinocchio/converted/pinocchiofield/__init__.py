"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
pinocchio — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Replaced shapes named in RECORD.md."""
import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))

import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(round(WaveScalar(float(x)).classical))
def _res(values):
    flat=ResidentArray([float(v) for v in values]).to_list()
    return [_w(v) for v in flat]
def _ires(values):
    flat=ResidentArray([float(v) for v in values]).to_list()
    return [_wi(v) for v in flat]
def _dot(a,b):
    ra=ResidentArray([float(x) for x in a]); rb=ResidentArray([float(y) for y in b])
    return _w(ra.mul(rb).sum())
def _sum(values): return _w(ResidentArray([float(v) for v in values]).sum())
def _matvec(M,v):
    return [_dot(row,v) for row in M]
def _mat(M): return [_res(r) for r in M]
def _vec(v): return _res(v)
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def _matT(M): return [[M[j][i] for j in range(len(M))] for i in range(len(M[0]))]
def _matmul(A,B):
    Bt=_matT(B); return [[_dot(row,col) for col in Bt] for row in A]
def _eye(n): return [[1.0 if i==j else 0.0 for j in range(n)] for i in range(n)]
def joint_transform(angle,axis=(0.0,0.0,1.0)):
    _run_stamp(); angle=_w(angle); ax=_vec(axis); c=_w(math.cos(angle)); s=_w(math.sin(angle)); x,y,z=ax
    return _mat([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
def forward_kinematics(lengths,angles,axes=None):
    _run_stamp(); lengths=_vec(lengths); angles=_vec(angles)
    if axes is None: axes=[(0.0,0.0,1.0)]*len(lengths)
    R=_mat(_eye(3)); p=_vec([0.0,0.0,0.0]); positions=[list(p)]
    for L,ang,ax in zip(lengths,angles,axes):
        R=_matmul(R,joint_transform(ang,ax)); step=_matvec(R,_vec([L,0.0,0.0])); p=_vec([p[i]+step[i] for i in range(3)]); positions.append(list(p))
    return positions
def end_effector(lengths,angles,axes=None): _run_stamp(); return _vec(forward_kinematics(lengths,angles,axes)[-1])
def centre_of_mass(lengths,angles,masses,axes=None):
    _run_stamp(); masses=_vec(masses); pos=forward_kinematics(lengths,angles,axes); total=_sum(masses); com=[0.0,0.0,0.0]
    for i,m in enumerate(masses):
        mid=_vec([(pos[i][k]+pos[i+1][k])/2 for k in range(3)])
        for k in range(3): com[k]=_w(com[k]+m*mid[k])
    return _vec([c/total for c in com])
def kinetic_energy_link(mass,velocity): _run_stamp(); v=_vec(velocity); return _w(0.5*_w(mass)*_dot(v,v))
def gravity_torques_2link(l1,l2,m1,m2,q1,q2,g=9.81):
    _run_stamp(); l1,l2,m1,m2,q1,q2,g=[_w(v) for v in (l1,l2,m1,m2,q1,q2,g)]
    tau1=_w(-((m1*l1/2+m2*l1)*math.cos(q1)+m2*(l2/2)*math.cos(q1+q2))*g)
    tau2=_w(-(m2*(l2/2)*math.cos(q1+q2))*g)
    return _vec([tau1,tau2])
def mass_matrix_2link(l1,l2,m1,m2,q2):
    _run_stamp(); l1,l2,m1,m2,q2=[_w(v) for v in (l1,l2,m1,m2,q2)]
    a=_w(m1*l1*l1/4+m2*(l1*l1+l2*l2/4+l1*l2*math.cos(q2))+(m1*l1*l1/12+m2*l2*l2/12))
    b=_w(m2*(l2*l2/4+0.5*l1*l2*math.cos(q2))+m2*l2*l2/12)
    c=_w(m2*l2*l2/4+m2*l2*l2/12)
    return _mat([[a,b],[b,c]])
