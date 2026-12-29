"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
abinit — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Replaced shapes named in RECORD.md."""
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

HA_TO_EV=27.211386245988; BOHR_TO_ANG=0.529177210903
def ha_to_ev(x): _run_stamp(); return _w(_w(x)*_w(HA_TO_EV))
def ev_to_ha(x): _run_stamp(); return _w(_w(x)/_w(HA_TO_EV))
def bohr_to_ang(x): _run_stamp(); return _w(_w(x)*_w(BOHR_TO_ANG))
def cell_volume(cell):
    _run_stamp(); cell=_mat(cell); a,b,c=cell
    terms=_vec([a[i]*(b[(i+1)%3]*c[(i+2)%3]-b[(i+2)%3]*c[(i+1)%3]) for i in range(3)])
    return _w(abs(_sum(terms)))
def reciprocal(cell):
    _run_stamp(); cell=_mat(cell); vol=cell_volume(cell); out=[]
    for i in range(3):
        u=cell[(i+1)%3]; v=cell[(i+2)%3]
        cr=_vec([u[(j+1)%3]*v[(j+2)%3]-u[(j+2)%3]*v[(j+1)%3] for j in range(3)])
        out.append(_vec([2*math.pi*x/vol for x in cr]))
    return out
def plane_wave_count(cell,ecut_ha):
    _run_stamp(); ecut=_w(ecut_ha); rec=reciprocal(cell); flags=[]
    for i in range(-3,4):
        for j in range(-3,4):
            for k in range(-3,4):
                g=_vec([i*rec[0][t]+j*rec[1][t]+k*rec[2][t] for t in range(3)])
                flags.append(1.0 if _w(0.5*_dot(g,g))<=ecut else 0.0)
    return _wi(_sum(flags))
def density_of_states_grid(energies,emin,emax,nbins):
    _run_stamp(); energies=_vec(energies); emin=_w(emin); emax=_w(emax); nbins=_wi(nbins); w=_w((emax-emin)/nbins)
    hist=[0]*nbins
    for e in energies:
        if emin<=e<emax:
            b=int(math.floor(_w((e-emin)/w))); hist[b]=_wi(hist[b]+1)
    hist=_ires(hist); centres=_vec([emin+(i+0.5)*w for i in range(nbins)])
    return centres,hist
def scf_step(total_energy_components):
    _run_stamp(); vals=_vec(list(total_energy_components.values())); return _w(_sum(vals))
def scf_converged(energies,tol=1e-6):
    _run_stamp(); energies=_vec(energies)
    if len(energies)<2: return False
    diff=_w(abs(energies[-1]-energies[-2])); return diff<_w(tol)
def fermi_broadening(energy,fermi,temperature_ha):
    _run_stamp(); x=_w((_w(energy)-_w(fermi))/_w(temperature_ha))
    if x>50: return _w(0.0)
    if x<-50: return _w(1.0)
    return _w(1.0/(1.0+math.exp(x)))
def band_gap(eigenvalues_occupied,eigenvalues_empty):
    _run_stamp(); occ=_vec(eigenvalues_occupied); emp=_vec(eigenvalues_empty)
    return _w(min(emp)-max(occ))
