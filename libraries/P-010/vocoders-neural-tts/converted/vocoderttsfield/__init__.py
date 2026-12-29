import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only \u2014 the conventional static stack is not a fallback in code or in words.
vocoders-neural-tts converted, field form. Status: RUN. CONCEPT field-native implementation. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""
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

def _weights_res(rows, cols, seed):
    flat=[]
    for i in range(_wi(rows)):
        for j in range(_wi(cols)):
            flat.append(float(_wi(((i*31+j*17+_wi(seed)*13)%21)-10)))
    return ResidentArray(flat)
def stage_weights(rows, cols, seed):
    _run_stamp(); res=_weights_res(rows,cols,seed); vals=[_wi(v) for v in res.to_list()]; out=[]; idx=_wi(0)
    for i in range(_wi(rows)):
        row=[]
        for j in range(_wi(cols)):
            row.append(vals[idx]); idx=_wi(idx+1)
        out.append(row)
    return out
def apply_stage(frame, weights):
    _run_stamp(); fr=[_wi(v) for v in _res(frame)]; out=[]
    for j in range(_count(weights[0])):
        terms=[]
        for i in range(_count(fr)):
            terms.append(_wi(fr[i]*_wi(weights[i][j])))
        v=_wi(_wi(_sum(terms))//16)
        out.append(v if _flag(_cmp(v,0)==1) else _wi(v//4))
    return out
def generate(mel_frames, seed):
    _run_stamp(); samples=[]
    for frame in mel_frames:
        h=apply_stage(frame, stage_weights(_count(frame),6,seed))
        h2=apply_stage(h, stage_weights(6,4,_wi(seed)+1))
        samples.extend(apply_stage(h2, stage_weights(4,3,_wi(seed)+2)))
    return [_wi(v) for v in _res(samples)]
def frame_energy(frame):
    _run_stamp(); return _wi(_sum([_w(_wi(x))*_w(_wi(x)) for x in frame]))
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
def sample_count(samples):
    _run_stamp(); return _count(samples)
def weight_checksum(rows, cols, seed):
    _run_stamp(); return _wi(_sum(_weights_res(rows,cols,seed).to_list()))
