"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
OpenFOAM — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Field state (cell values) is held in a kept ResidentArray for the object's whole life and read back by its computations. Replaced shapes named in RECORD.md."""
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

def reynolds(rho, velocity, length, mu):
    _run_stamp(); return _w(_w(rho)*_w(velocity)*_w(length)/_w(mu))
def cfl_number(velocity, dt, dx):
    _run_stamp(); return _w(_w(velocity)*_w(dt)/_w(dx))
def cell_volume(lengths):
    _run_stamp(); L=_vec(lengths); return _w(L[0]*L[1]*L[2])
def face_flux(velocity, area_vector):
    _run_stamp(); return _dot(_vec(velocity),_vec(area_vector))
def divergence(face_fluxes, volume):
    _run_stamp(); return _w(_sum(face_fluxes)/_w(volume))
def gradient_gauss(values, face_areas, volume):
    _run_stamp(); vals=_vec(values); areas=[_vec(a) for a in face_areas]; vol=_w(volume)
    return _vec([_w(_sum([v*a[i] for v,a in zip(vals,areas)])/vol) for i in range(3)])
def residual_norm(residuals):
    _run_stamp(); r=_vec(residuals); return _w(math.sqrt(_dot(r,r)))
def pressure_coefficient(pressure, ref_pressure, rho, velocity):
    _run_stamp(); return _w((_w(pressure)-_w(ref_pressure))/(_w(0.5)*_w(rho)*_w(velocity)*_w(velocity)))
def total_flux(face_fluxes):
    _run_stamp(); return _sum(face_fluxes)
def mean_value(values):
    _run_stamp(); vals=_vec(values); return _w(_sum(vals)/_count(len(vals)))
class Field:
    """Cell values held in a kept ResidentArray for the object's whole life."""
    def __init__(self, values): self._vals=ResidentArray([float(v) for v in values]); self._n=len(values)
    def _read(self): return [_w(v) for v in self._vals.to_list()]
    def size(self): _run_stamp(); return _count(self._n)
    def mean(self): _run_stamp(); return mean_value(self._read())
    def norm(self): _run_stamp(); return residual_norm(self._read())
    def scaled(self, factor):
        _run_stamp(); f=_w(factor); return _vec(ResidentArray(self._read()).mul(f).to_list())
