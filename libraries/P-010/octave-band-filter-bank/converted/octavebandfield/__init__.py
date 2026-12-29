import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only \u2014 the conventional static stack is not a fallback in code or in words.
octave-band-filter-bank converted, field form. Status: RUN. CONCEPT field-native implementation. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""
import math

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

CENTRES=[125,250,500,1000,2000,4000,8000,16000]
def _centres_res(): return ResidentArray([float(_wi(c)) for c in CENTRES])
def centre_frequencies():
    _run_stamp(); return [_wi(v) for v in _centres_res().to_list()]
def band_count():
    _run_stamp(); return _count(_centres_res().to_list())
def centre_frequency(k):
    _run_stamp(); return _wi(_centres_res().to_list()[_wi(k)])
def upper_edge(k):
    _run_stamp(); return _wi(int(_w(_centres_res().to_list()[_wi(k)])*1.41421356))
def lower_edge(k):
    _run_stamp(); return _wi(int(_w(_centres_res().to_list()[_wi(k)])/1.41421356))
def band_index(freq):
    _run_stamp(); f=_wi(freq)
    for k in range(_count(CENTRES)):
        if _flag(_cmp(f,upper_edge(k))==-1): return _wi(k)
    return _wi(_count(CENTRES)-1)
def band_energies(freqs, energies):
    _run_stamp(); res=ResidentArray([0.0]*_count(CENTRES))
    for f,e in zip(freqs,energies):
        idx=band_index(f); ev=_wi(e)
        one=[0.0]*_count(CENTRES); one[idx]=float(ev)
        res=res.add(ResidentArray(one))
    return [_wi(v) for v in res.to_list()]
def total_energy(energies):
    _run_stamp(); return _wi(_sum([_wi(e) for e in energies]))
def band_level_x100(e):
    _run_stamp(); ev=_wi(e)
    if _flag(_cmp(ev,0)==1): return _wi(int(round(1000*math.log10(_w(ev)))))
    return _wi(0)
def band_levels(energies):
    _run_stamp(); return [band_level_x100(e) for e in energies]
def dominant_band(energies):
    _run_stamp(); vals=[_wi(e) for e in energies]; best=_wi(0)
    for k in range(1,_count(vals)):
        if _flag(_cmp(vals[k],vals[best])==1): best=_wi(k)
    return best
def band_share_x1000(energies, k):
    _run_stamp(); t=total_energy(energies)
    if _flag(_cmp(t,0)==1): return _wi([_wi(e) for e in energies][_wi(k)]*1000//t)
    return _wi(0)
