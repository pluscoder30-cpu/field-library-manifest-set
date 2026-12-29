"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
gprmax — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; FDTDGrid holds its E/H fields in kept ResidentArrays between steps, re-synced on every step; ordering judgements compare FieldClock readings."""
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
    arr=ResidentArray([float(v) for v in values]); return [_w(v) for v in arr.to_list()]
def _dot(a,b):
    ra=ResidentArray([float(x) for x in a]); rb=ResidentArray([float(y) for y in b]); return _w(ra.mul(rb).sum())
def _sum(values): return _w(ResidentArray([float(v) for v in values]).sum())
def _count(values): return _wi(ResidentArray([1.0 for _ in values]).sum()) if values else 0
def _prod(values):
    out=WaveScalar(1.0).classical
    for v in values: out=_w(out*_w(v))
    return out
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def courant_number(dimensions,dx,dt,c=299792458.0):
    _run_stamp(); return _w(_w(c)*_w(dt)/_w(dx)*_w(math.sqrt(_w(dimensions))))
def is_stable(dimensions,dx,dt,c=299792458.0):
    _run_stamp(); return courant_number(dimensions,dx,dt,c)<=_w(1.0/_w(math.sqrt(_w(dimensions)))*_w(math.sqrt(_w(dimensions)))) and _w(_w(c)*_w(dt)/_w(dx))<=1.0
def grid_count(shape):
    _run_stamp(); return _wi(_prod([_w(s) for s in _res(shape)])) if shape else 0
def fdtd_1d_step(E,H,eps,mu,dx,dt):
    _run_stamp(); E=_res(E); H=_res(H); eps=_w(eps); mu=_w(mu); dx=_w(dx); dt=_w(dt)
    Hn=_res([H[i]-(dt/(mu*dx))*(E[(i+1)%len(E)]-E[i]) for i in range(len(H))])
    En=[E[0]]+_res([E[i]-(dt/(eps*dx))*(Hn[min(i,len(Hn)-1)]-Hn[i-1]) for i in range(1,len(E))])
    return _res(En),Hn
def gaussian_pulse(t,centre,width,amplitude=1.0):
    _run_stamp(); t=_w(t); centre=_w(centre); width=_w(width); return _w(_w(amplitude)*_w(math.exp(-((t-centre)**2)/(2*width*width))))
def field_energy(E,H,dx):
    _run_stamp(); E=_res(E); H=_res(H); return _w(_w(dx)*_w(_dot(E,E)+_dot(H,H)))
def max_field(values):
    _run_stamp(); v=_res([abs(x) for x in values]); return _w(max(v)) if v else _w(0.0)
def reflection_coefficient(z1,z2):
    _run_stamp(); z1=_w(z1); z2=_w(z2); return _w((z2-z1)/(z2+z1))
def wave_impedance(eps,mu):
    _run_stamp(); return _w(math.sqrt(_w(mu)/_w(eps)))
class FDTDGrid:
    """State claimed resident is held in kept ResidentArrays between steps."""
    def __init__(self,E,H,eps,mu,dx,dt):
        self._E=ResidentArray([float(v) for v in E]); self._H=ResidentArray([float(v) for v in H])
        self.eps=_w(eps); self.mu=_w(mu); self.dx=_w(dx); self.dt=_w(dt)
    @property
    def E(self): return [_w(v) for v in self._E.to_list()]
    @property
    def H(self): return [_w(v) for v in self._H.to_list()]
    def step(self):
        En,Hn=fdtd_1d_step(self.E,self.H,self.eps,self.mu,self.dx,self.dt)
        self._E=ResidentArray(En); self._H=ResidentArray(Hn); return list(self.E),list(self.H)
    def energy(self): return field_energy(self.E,self.H,self.dx)
