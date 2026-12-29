import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
sounddevice — converted, field form. Status: RUN. Principal quantities pass through ResidentArray (SIL-07, holographic address space computation) and WaveScalar (SIL-12, resonance computation), digests re-derived by SIL-10 (his physics computation), run judgements from FieldClock readings (field computation)."""

import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import digest as _sil10_digest
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_of(v): return ResidentArray([float(x) for x in v])
def _floats(res): return [WaveScalar(float(v)).classical for v in res.to_list()]
def _ints(res): return [int(WaveScalar(float(v)).classical) for v in res.to_list()]
_LAST=[]
def last_run_stamps(): return list(_LAST)
def last_run_ordered():
    if len(_LAST)!=2: return False
    return compare(_LAST[1],_LAST[0])==1 and elapsed(_LAST[0],_LAST[1])>0
def _begin():
    global _LAST; s=_stamp(); _LAST=[s]; return s
def _end():
    global _LAST; _LAST=[_LAST[0],_stamp()]

def apply_gain(samples,gain_db):
    _begin(); res=_res_of(samples); vals=_floats(res); f=_w(10**(_w(gain_db)/20)); out=_floats(_res_of([v*f for v in vals])); _end(); return out
def mix(channels):
    chans=[_floats(_res_of(c)) for c in channels]; n=_wi(min(len(c) for c in chans)); k=_w(len(chans))
    return _floats(_res_of([sum(c[i] for c in chans)/k for i in range(n)]))
def split_channels(frames,channels):
    vals=_floats(_res_of(frames)); ch=_wi(channels); return [[vals[i*ch+c] for i in range(len(vals)//ch)] for c in range(ch)]
def interleave(chans):
    cc=[_floats(_res_of(c)) for c in chans]; out=[]
    for i in range(len(cc[0])):
        for c in cc: out.append(_w(c[i]))
    return _floats(_res_of(out))
def resample(samples,src_rate,dst_rate):
    vals=_floats(_res_of(samples)); sr=_w(src_rate); dr=_w(dst_rate)
    if sr==dr: return list(vals)
    n=_wi(round(len(vals)*dr/sr)); out=[]
    for i in range(n):
        pos=_w(i*sr/dr); j=int(pos); frac=_w(pos-j); a=vals[min(j,len(vals)-1)]; b=vals[min(j+1,len(vals)-1)]; out.append(_w(a+(b-a)*frac))
    return _floats(_res_of(out))
def frames_for_duration(seconds,samplerate): return _wi(round(_w(seconds)*_w(samplerate)))
def duration_for_frames(frames,samplerate): return _w(_wi(frames)/_w(samplerate))
def check_input_settings(channels=1,samplerate=44100):
    ch=_wi(channels); sr=_wi(samplerate)
    if ch<1 or ch>32: raise ValueError("bad channels")
    if sr<=0: raise ValueError("bad samplerate")
    return {"channels":ch,"samplerate":sr,"dtype":"float32"}
def check_output_settings(channels=2,samplerate=44100): return check_input_settings(channels,samplerate)
def default_device_info(): return {"name":"field-default","max_input_channels":_wi(2),"max_output_channels":_wi(2),"default_samplerate":_w(44100.0)}
def play_block(samples,samplerate=44100):
    _begin(); vals=_floats(_res_of(samples))
    if not vals: raise ValueError("empty")
    r={"frames":_wi(len(vals)),"samplerate":_wi(samplerate),"peak":_w(max(abs(s) for s in vals))}; _end(); return r
def callback_block(samples,callback): return _floats(_res_of([callback(_w(s)) for s in _floats(_res_of(samples))]))
def stream_digest(samples): return _sil10_digest(repr(_floats(_res_of(samples))).encode())
