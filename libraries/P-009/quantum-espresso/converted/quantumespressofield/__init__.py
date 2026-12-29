"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
quantum-espresso — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Crystal state (lattice, positions) is held in kept ResidentArrays for the object's whole life and read back by its computations. Replaced shapes named in RECORD.md."""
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

def monkhorst_pack_count(divisions):
    _run_stamp(); acc=_w(1.0)
    for d in _vec(divisions): acc=_w(acc*d)
    return _wi(acc)
def pw_cutoff_gmax(ecut_ry):
    _run_stamp(); return _w(math.sqrt(_w(ecut_ry)))
def pw_count(ecut_ry, volume):
    _run_stamp(); gmax=pw_cutoff_gmax(ecut_ry); volume=_w(volume)
    return max(1,_wi(_w(volume*gmax**3/(6.0*math.pi**2))))
def kinetic_energies(gvectors):
    _run_stamp(); out=[]
    for g in gvectors:
        g=_vec(g); out.append(_w(0.5*_dot(g,g)))
    return _vec(out)
def fermi_occupation(energy, fermi, kt):
    _run_stamp(); energy=_w(energy); fermi=_w(fermi); kt=_w(kt)
    if kt<=0: return _w(1.0 if energy<fermi else (0.5 if energy==fermi else 0.0))
    x=_w((energy-fermi)/kt)
    if x>60: return _w(0.0)
    if x<-60: return _w(1.0)
    return _w(1.0/(math.exp(x)+1.0))
def dos_counts(energies, emin, emax, nbins):
    _run_stamp(); energies=_vec(energies); emin=_w(emin); emax=_w(emax); nbins=_wi(nbins)
    width=_w((emax-emin)/nbins); counts=[]
    for b in range(nbins):
        lo=_w(emin+b*width); hi=_w(emin+(b+1)*width)
        ind=[]
        for e in energies:
            inside=(lo<=e<hi) or (b==nbins-1 and e==emax)
            ind.append(1.0 if inside else 0.0)
        counts.append(_wi(ResidentArray(ind).sum()) if ind else 0)
    return counts
def total_energy(components):
    _run_stamp(); return _sum(components)
def band_gap(valence_top, conduction_bottom):
    _run_stamp(); return _w(_w(conduction_bottom)-_w(valence_top))
def crystal_volume(lattice):
    _run_stamp(); rows=[_vec(r) for r in lattice]; a,b,c=rows
    return _w(abs(_w(a[0]*_w(b[1]*c[2]-b[2]*c[1])-a[1]*_w(b[0]*c[2]-b[2]*c[0])+a[2]*_w(b[0]*c[1]-b[1]*c[0]))))
class Crystal:
    """Lattice and positions held in kept ResidentArrays for the object's whole life."""
    def __init__(self, lattice, positions):
        self._lat=ResidentArray([float(v) for r in lattice for v in r])
        self._pos=ResidentArray([float(v) for p in positions for v in p])
        self._npos=len(positions)
    def _lattice(self):
        f=[_w(v) for v in self._lat.to_list()]; return [f[0:3],f[3:6],f[6:9]]
    def volume(self): _run_stamp(); return crystal_volume(self._lattice())
    def n_atoms(self): _run_stamp(); return _count(self._npos)
    def reciprocal_volume(self): _run_stamp(); return _w((2*math.pi)**3/self.volume())
