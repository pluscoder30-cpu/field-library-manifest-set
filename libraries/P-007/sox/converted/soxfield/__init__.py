import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
sox — converted, field form. Status: RUN. Principal quantities pass through ResidentArray (SIL-07, holographic address space computation) and WaveScalar (SIL-12, resonance computation), digests re-derived by SIL-10 (his physics computation), run judgements from FieldClock readings (field computation)."""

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

def gain(samples,db):
    _begin(); vals=_floats(_res_of(samples)); f=_w(10**(_w(db)/20)); out=_floats(_res_of([v*f for v in vals])); _end(); return out
def volume(samples,factor): return _floats(_res_of([v*_w(factor) for v in _floats(_res_of(samples))]))
def dc_shift(samples,shift): return _floats(_res_of([v+_w(shift) for v in _floats(_res_of(samples))]))
def reverse(samples): return _floats(_res_of(list(reversed(_floats(_res_of(samples))))))
def trim(samples,start,end=None): return _floats(_res_of(_floats(_res_of(samples))[_wi(start):(_wi(end) if end is not None else None)]))
def pad(samples,before,after,fill=0.0): return _floats(_res_of([_w(fill)]*_wi(before)+_floats(_res_of(samples))+[_w(fill)]*_wi(after)))
def concat(*blocks):
    out=[]
    for b in blocks: out.extend(_floats(_res_of(b)))
    return _floats(_res_of(out))
def resample(samples,src,dst):
    vals=_floats(_res_of(samples)); sr=_w(src); dr=_w(dst); n=_wi(round(len(vals)*dr/sr)); out=[]
    for i in range(n):
        pos=_w(i*sr/dr); j=int(pos); fr=_w(pos-j); a=vals[min(j,len(vals)-1)]; b=vals[min(j+1,len(vals)-1)]; out.append(_w(a+(b-a)*fr))
    return _floats(_res_of(out))
def to_mono(frames):
    vals=_floats(_res_of(frames)); return _floats(_res_of([_w((vals[i]+vals[i+1])/2) for i in range(0,len(vals)-1,2)]))
def to_stereo(mono):
    out=[]
    for s in _floats(_res_of(mono)): out.extend([_w(s),_w(s)])
    return _floats(_res_of(out))
def stats(samples):
    vals=_floats(_res_of(samples))
    if not vals: raise ValueError("empty")
    rms=_w(math.sqrt(sum(s*s for s in vals)/_wi(len(vals)))); return {"min":_w(min(vals)),"max":_w(max(vals)),"mean":_w(sum(vals)/len(vals)),"rms":rms,"length":_wi(len(vals))}
def norm(samples,peak=1.0):
    vals=_floats(_res_of(samples)); m=_w(max(abs(s) for s in vals)); return _floats(_res_of([s/m*_w(peak) for s in vals])) if m else list(vals)
def fade(samples,fade_in,fade_out):
    out=_floats(_res_of(samples)); n=_wi(len(out)); fi=_wi(fade_in); fo=_wi(fade_out)
    for i in range(min(fi,n)): out[i]=_w(out[i]*(i/fi if fi else 1))
    for i in range(min(fo,n)): out[n-1-i]=_w(out[n-1-i]*(i/fo if fo else 1))
    return _floats(_res_of(out))
def effect_digest(samples): return _sil10_digest(repr(_floats(_res_of(samples))).encode())
