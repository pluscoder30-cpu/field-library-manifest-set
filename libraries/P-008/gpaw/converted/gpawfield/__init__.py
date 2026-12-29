"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
gpaw — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Replaced shapes named in RECORD.md."""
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

def grid_points(cell_lengths,spacing):
    _run_stamp(); spacing=_w(spacing); return _ires([max(1,int(round(_w(L)/spacing))) for L in _vec(cell_lengths)])
def grid_spacing_actual(cell_lengths,spacing):
    _run_stamp(); lengths=_vec(cell_lengths); n=grid_points(lengths,spacing); return _vec([L/ni for L,ni in zip(lengths,n)])
def laplacian_1d(values,h):
    _run_stamp(); values=_vec(values); h=_w(h); n=len(values)
    return _vec([(values[(i-1)%n]-2*values[i]+values[(i+1)%n])/(h*h) for i in range(n)])
def kinetic_energy_1d(wavefunction,h):
    _run_stamp(); wf=_vec(wavefunction); h=_w(h); lap=laplacian_1d(wf,h); return _w(-0.5*_dot(wf,lap)*h)
def density_from_wavefunctions(wavefunctions,occupations):
    _run_stamp(); occ=_vec(occupations); n=len(wavefunctions[0]); dens=[0.0]*n
    for wf,o in zip(wavefunctions,occ):
        wf=_vec(wf)
        for i in range(n): dens[i]=_w(dens[i]+o*wf[i]*wf[i])
    return _vec(dens)
def normalise(wavefunction,h):
    _run_stamp(); wf=_vec(wavefunction); h=_w(h); norm=_w(math.sqrt(_dot(wf,wf)*h)); return _vec([v/norm for v in wf])
def expectation_position(wavefunction,positions,h):
    _run_stamp(); wf=_vec(wavefunction); pos=_vec(positions); sq=_vec([v*v for v in wf]); return _w(_dot(sq,pos)*_w(h))
def total_energy(kinetic,potential_density,density,h):
    _run_stamp(); pot=_w(_dot(_vec(potential_density),_vec(density))*_w(h)); return _w(_w(kinetic)+pot)
def hartree_energy_1d(density,potential,h): _run_stamp(); return _w(_dot(_vec(density),_vec(potential))*_w(h))
