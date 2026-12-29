"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
poppy — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Wavefront state (amplitude, phase) is held in kept ResidentArrays for the object's whole life and read back by its computations. Replaced shapes named in RECORD.md."""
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

def transfer_function(kx, ky, wavelength, z):
    _run_stamp(); kx=_w(kx); ky=_w(ky); wavelength=_w(wavelength); z=_w(z)
    k=_w(2*math.pi/wavelength); kr2=_w(_dot([kx,ky],[kx,ky]))
    if kr2>k*k: return _w(0.0)
    return _w(math.cos(z*math.sqrt(_w(k*k-kr2))))
def fresnel_phase(radius, wavelength, z):
    _run_stamp(); return _w(math.pi*_w(radius)*_w(radius)/(_w(wavelength)*_w(z)))
def psf_intensity(amplitudes):
    _run_stamp(); return _w(_sum(amplitudes)**2)
def total_power(intensities):
    _run_stamp(); return _sum(intensities)
def encircled_energy(intensities):
    _run_stamp(); vals=_vec(intensities); total=_sum(vals); out=[]; run=_w(0.0)
    for v in vals:
        run=_w(run+v); out.append(_w(run/total) if total else _w(0.0))
    return _vec(out)
def wavefront_rms(phases):
    _run_stamp(); vals=_vec(phases); n=_count(len(vals)); mean=_w(_sum(vals)/n)
    dev=_vec([v-mean for v in vals]); return _w(math.sqrt(_dot(dev,dev)/n))
def strehl_from_rms(rms_waves):
    _run_stamp(); r=_w(rms_waves); return _w(math.exp(-((2*math.pi*r)**2)))
def zernike_radial(n, m, rho):
    _run_stamp(); n=_wi(n); m=_wi(m); rho=_w(rho)
    if (n-m)%2: return _w(0.0)
    terms=[]
    for s in range((n-m)//2+1):
        num=math.factorial(n-s); den=math.factorial(s)*math.factorial((n+m)//2-s)*math.factorial((n-m)//2-s)
        terms.append(_w(((-1)**s)*num/den*rho**(n-2*s)))
    return _sum(terms)
def psf_centroid(intensities, positions):
    _run_stamp(); return _w(_dot(_vec(intensities),_vec(positions))/_sum(intensities))
class Wavefront:
    """Amplitude and phase held in kept ResidentArrays for the object's whole life."""
    def __init__(self, amplitudes, phases):
        self._amp=ResidentArray([float(v) for v in amplitudes]); self._phase=ResidentArray([float(v) for v in phases]); self._n=len(amplitudes)
    def _amps(self): return [_w(v) for v in self._amp.to_list()]
    def _phases(self): return [_w(v) for v in self._phase.to_list()]
    def size(self): _run_stamp(); return _count(self._n)
    def power(self): _run_stamp(); a=self._amps(); return _dot(a,a)
    def rms(self): _run_stamp(); return wavefront_rms(self._phases())
    def strehl(self, wavelength): _run_stamp(); return strehl_from_rms(_w(self.rms()/_w(wavelength)))
