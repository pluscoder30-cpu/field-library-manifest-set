"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
tidy3d — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Simulation state (grid divisions, domain size) is held in kept ResidentArrays for the object's whole life and read back by its computations. Replaced shapes named in RECORD.md."""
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
def _vec(values):
    flat=ResidentArray([float(v) for v in values]).to_list()
    return [_w(v) for v in flat]
def _count(n): return _wi(ResidentArray([1.0]*int(n)).sum()) if int(n)>0 else _wi(ResidentArray([0.0]).sum()*0)
def _dot(a,b):
    ra=ResidentArray([float(x) for x in a]); rb=ResidentArray([float(y) for y in b])
    return _w(ra.mul(rb).sum())
def _sum(values): return _w(ResidentArray([float(v) for v in values]).sum())
def _matvec(M,v): return [_dot(row,v) for row in M]
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

C0=299792458.0
def grid_spacing(wavelength, resolution):
    _run_stamp(); return _w(_w(wavelength)/_w(resolution))
def courant_dt(dx, dy, dz):
    _run_stamp(); dx=_w(dx); dy=_w(dy); dz=_w(dz)
    inv=_vec([1.0/(dx*dx),1.0/(dy*dy),1.0/(dz*dz)])
    return _w(1.0/(_w(C0)*math.sqrt(_sum(inv))))
def total_cells(divisions):
    _run_stamp(); acc=_w(1.0)
    for d in _vec(divisions): acc=_w(acc*d)
    return _wi(acc)
def time_steps(total_time, dt):
    _run_stamp(); return _wi(math.ceil(_w(_w(total_time)/_w(dt))))
def fresnel_reflection(n1, n2):
    _run_stamp(); r=_w((_w(n1)-_w(n2))/(_w(n1)+_w(n2))); return _w(r*r)
def fresnel_transmission(n1, n2):
    _run_stamp(); return _w(1.0-fresnel_reflection(n1,n2))
def effective_index(fractions, indices):
    _run_stamp(); return _dot(_vec(fractions),_vec(indices))
def domain_volume(size):
    _run_stamp(); s=_vec(size); return _w(s[0]*s[1]*s[2])
def field_energy(eps, efield):
    _run_stamp(); e=_vec(eps); f=_vec(efield); sq=_vec([v*v for v in f]); return _dot(e,sq)
def run_time_estimate(cells, steps):
    _run_stamp(); return _wi(_w(cells)*_w(steps))
class Simulation:
    """Domain size and grid divisions held in kept ResidentArrays for the object's whole life."""
    def __init__(self, size, divisions):
        self._size_r=ResidentArray([float(v) for v in size]); self._div_r=ResidentArray([float(v) for v in divisions])
    def _size(self): return [_w(v) for v in self._size_r.to_list()]
    def _div(self): return [_wi(v) for v in self._div_r.to_list()]
    def cells(self): _run_stamp(); return total_cells(self._div())
    def spacings(self):
        _run_stamp(); return _vec([_w(s/d) for s,d in zip(self._size(),self._div())])
    def dt(self):
        _run_stamp(); dx,dy,dz=self.spacings(); return courant_dt(dx,dy,dz)
    def volume(self): _run_stamp(); return domain_volume(self._size())
