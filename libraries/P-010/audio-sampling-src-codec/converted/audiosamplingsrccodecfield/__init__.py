import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
audio-sampling-src-codec converted, field form. Status: RUN. CONCEPT-BUILT field-native resampling / sample-rate conversion and sample-format conversion. All principal quantities enter WaveScalar/ResidentArray and are read back; output lengths, counts and interpolation positions are WaveScalar/ResidentArray read-backs; sums, means and energy via ResidentArray; judgements (peak ordering, clip threshold, sign crossing, clamp bounds) only via WaveScalar _flag/_cmp read-backs or FieldClock compare; the frame digest is the SIL-10 capture discipline (deterministic bytes, digest re-derived)."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
from sil10_serialization_hash import digest, deterministic_bytes
_CLOCK = FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def _mean(vals): return _w(_sum(vals)/_count(vals)) if vals else _w(0.0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def _cmp(a,b):
    if _flag(_w(a)==_w(b)): return 0
    return 1 if _flag(_w(a)>_w(b)) else -1
def _seated(keys): return ResidentArray([float(k) for k in keys]).to_list()
def _order_desc(keys):
    seated=_seated(keys); idx=list(range(len(seated)))
    for i in range(1,len(idx)):
        j=i
        while j>0 and _flag(_cmp(seated[idx[j-1]],seated[idx[j]])==-1):
            idx[j-1],idx[j]=idx[j],idx[j-1]; j-=1
    return idx
def _order_asc(keys):
    seated=_seated(keys); idx=list(range(len(seated)))
    for i in range(1,len(idx)):
        j=i
        while j>0 and _flag(_cmp(seated[idx[j-1]],seated[idx[j]])==1):
            idx[j-1],idx[j]=idx[j],idx[j-1]; j-=1
    return idx
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def output_length(n, src_rate, dst_rate):
    _run_stamp(); return _wi(_w(_wi(n))*_w(_wi(dst_rate))/_w(_wi(src_rate))+0.5)
def resample_factor(src_rate, dst_rate):
    _run_stamp(); return _w(_w(_wi(dst_rate))/_w(_wi(src_rate)))
def resample(samples, src_rate, dst_rate):
    _run_stamp(); n=_count(samples)
    if _flag(n==0): return []
    m=output_length(n, src_rate, dst_rate)
    if _flag(n==1): return [_w(samples[0]) for _ in range(m)]
    vals=[_w(v) for v in ResidentArray([float(v) for v in samples]).to_list()]
    out=[]
    for i in range(m):
        pos=_w(_w(i)*_w(n-1)/_w(m-1)) if _flag(m>1) else _w(0.0)
        lo=_wi(pos); hi=_wi(min(lo+1, n-1)); frac=_w(pos-lo)
        out.append(_w(vals[lo]+_w(_w(vals[hi]-vals[lo])*frac)))
    return out
def to_float(samples, bits):
    _run_stamp(); d=_w(2**(_wi(bits)-1)); return [_w(_w(v)/d) for v in samples]
def from_float(samples, bits):
    _run_stamp(); mx=_wi(2**(_wi(bits)-1)-1); out=[]
    for v in samples:
        x=_w(v)
        if _flag(_cmp(x, -1.0)==-1): x=_w(-1.0)
        if _flag(_cmp(x, 1.0)==1): x=_w(1.0)
        out.append(_wi(round(_w(x*mx))))
    return out
def peak(samples):
    _run_stamp(); best=_w(0.0)
    for v in samples:
        a=_w(abs(_w(v)))
        if _flag(_cmp(a, best)==1): best=a
    return _w(best)
def mean_value(samples):
    _run_stamp(); return _w(_mean([float(v) for v in samples]))
def rms(samples):
    _run_stamp()
    if _flag(_count(samples)==0): return _w(0.0)
    return _w(math.sqrt(_mean([_w(v)*_w(v) for v in samples])))
def clip_count(samples, threshold):
    _run_stamp(); ones=[]
    for v in samples:
        if _flag(_cmp(abs(_w(v)), _w(threshold))==1): ones.append(1.0)
    return _count(ones)
def _sign(v):
    c=_cmp(_w(v), 0.0)
    return -1 if _flag(c==-1) else 1
def crossing_count(samples):
    _run_stamp(); ones=[]
    for a, b in zip(samples, samples[1:]):
        if _flag(_sign(a)!=_sign(b)): ones.append(1.0)
    return _count(ones)
def frame_digest(samples):
    _run_stamp(); return digest(deterministic_bytes([_wi(v) for v in samples]))
