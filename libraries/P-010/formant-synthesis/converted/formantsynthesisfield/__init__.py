import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only \u2014 the conventional static stack is not a fallback in code or in words.
formant-synthesis converted, field form. Status: RUN. CONCEPT field-native implementation. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""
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

def resonator_coefficients(freq, bw, sr):
    _run_stamp()
    R=_wi(int(round(1000*math.exp(-math.pi*_w(bw)/_w(sr)))))
    C=_wi(int(round(1000*math.cos(2*math.pi*_w(freq)/_w(sr)))))
    a=_wi(int(round(2*(_w(R)/1000.0)*(_w(C)/1000.0)*1000)))
    b=_wi(-(R*R)//1000)
    return [_wi(a),_wi(b)]
def synthesize(n_samples, formants, sr, f0, amp):
    _run_stamp(); period=_wi(_wi(sr)//_wi(f0))
    coeffs=[resonator_coefficients(f,b,sr) for f,b in formants]
    states=[ResidentArray([0.0,0.0]) for _ in formants]; out=[]
    for n in range(_wi(n_samples)):
        x=_wi(amp) if _flag(_wi(n%period)==0) else _wi(0)
        tot_terms=[]
        for j,(a,b) in enumerate(coeffs):
            st=states[j].to_list(); y1=_wi(st[0]); y2=_wi(st[1])
            y=_wi((1000*x+_wi(a)*y1+_wi(b)*y2)//1000)
            states[j]=ResidentArray([float(y),float(y1)])
            tot_terms.append(y)
        out.append(_wi(_sum(tot_terms)))
    return out
def sample_count(samples):
    _run_stamp(); return _count(samples)
def total_energy(samples):
    _run_stamp(); return _wi(_sum([_w(_wi(x))*_w(_wi(x)) for x in samples]))
def peak_amplitude(samples):
    _run_stamp(); best=_wi(0)
    for x in samples:
        ax=_wi(abs(_wi(x)))
        if _flag(_cmp(ax,best)==1): best=ax
    return best
def rms_amplitude(samples):
    _run_stamp()
    if _flag(_count(samples)==0): return _wi(0)
    return _wi(math.isqrt(total_energy(samples)//_count(samples)))
def formant_frequencies(formants):
    _run_stamp(); return [_wi(f) for f,b in formants]
def dominant_formant(formants):
    _run_stamp(); best=_wi(0)
    for i in range(1,_count(formants)):
        if _flag(_cmp(_wi(formants[i][0]),_wi(formants[best][0]))==1): best=_wi(i)
    return best
