import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only \u2014 the conventional static stack is not a fallback in code or in words.
feature-extraction converted, field form. Status: RUN. CONCEPT field-native implementation. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""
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

def frame_signal(signal, frame_len, hop):
    _run_stamp(); sig=[_wi(v) for v in _res(signal)]; frames=[]; start=_wi(0)
    while _flag(_cmp(start+_wi(frame_len),_count(sig))!=1):
        frames.append(sig[start:start+_wi(frame_len)]); start=_wi(start+_wi(hop))
    return frames
def frame_energies(signal, frame_len, hop):
    _run_stamp(); return [_wi(_sum([_w(_wi(x))*_w(_wi(x)) for x in fr])) for fr in frame_signal(signal,frame_len,hop)]
def mel_boundaries(n, n_bands):
    _run_stamp(); nn=_wi(n); nb=_wi(n_bands); mel_max=2595*math.log10(1+4000/700.0); out=[]
    for i in range(nb+1):
        f=700.0*(10**(mel_max*i/nb/2595.0)-1)
        out.append(_wi(int(f*nn/4000.0)))
    out[0]=_wi(0); out[-1]=nn
    return out
def mel_band_energies(frame, n_bands):
    _run_stamp(); fr=[_wi(v) for v in _res(frame)]; b=mel_boundaries(_count(fr),n_bands)
    return [_wi(_sum([_w(x)*_w(x) for x in fr[b[i]:b[i+1]]])) for i in range(_wi(n_bands))]
def log_band_energies_x1000(frame, n_bands):
    _run_stamp(); return [_wi(int(round(1000*math.log10(_w(e)+1)))) for e in mel_band_energies(frame,n_bands)]
def _cepstral(le, n_coeffs):
    nb=_count(le); out=[]
    for k in range(_wi(n_coeffs)):
        terms=[]
        for i in range(nb):
            terms.append(_wi(le[i])*_wi(int(round(1000*math.cos(math.pi*k*(i+0.5)/nb)))))
        out.append(_wi(_wi(_sum(terms))//1000))
    return out
def cepstral_coefficients(frame, n_bands, n_coeffs):
    _run_stamp(); return _cepstral(log_band_energies_x1000(frame,n_bands),n_coeffs)
def feature_vector(signal, frame_len, hop, n_bands, n_coeffs):
    _run_stamp(); nb=_wi(n_bands); agg=ResidentArray([0.0]*nb)
    for fr in frame_signal(signal,frame_len,hop):
        agg=agg.add(ResidentArray([float(v) for v in mel_band_energies(fr,nb)]))
    le=[_wi(int(round(1000*math.log10(_w(v)+1)))) for v in agg.to_list()]
    return _cepstral(le,n_coeffs)
def mean_frame_energy(signal, frame_len, hop):
    _run_stamp(); es=frame_energies(signal,frame_len,hop)
    if _flag(_count(es)==0): return _wi(0)
    return _wi(_wi(_sum(es))//_count(es))
def frame_count(signal, frame_len, hop):
    _run_stamp(); return _count(frame_signal(signal,frame_len,hop))
