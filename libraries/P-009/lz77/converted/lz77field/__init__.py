import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
lz77 converted, field form. Status: RUN. CONCEPT-BUILT field-native LZ77. DEFLATE homes zlib/zstd named, not ridden. Match lengths are ResidentArray sums of per-position match flags; offsets/lengths/codes pass through WaveScalar readback; counts are ResidentArray sums of ones."""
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
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0


WINDOW=32
def _match_len(text,j,i):
    flags=[]
    l=0
    while i+l < len(text) and text[j+l]==text[i+l] and l<16: flags.append(1.0); l+=1
    return _wi(ResidentArray(flags).sum()) if flags else 0
def compress(text):
    _run_stamp(); out=[]; i=0
    while i < len(text):
        best_len=0; best_off=0
        for j in range(max(0,i-WINDOW), i):
            l=_match_len(text,j,i)
            if l>best_len: best_len=l; best_off=_wi(i-j)
        if best_len>=2 and i+best_len < len(text):
            out.append([_wi(best_off),_wi(best_len),_wi(ord(text[i+best_len]))]); i+=best_len+1
        elif best_len>=2 and i+best_len==len(text):
            out.append([_wi(best_off),_wi(best_len),0]); i+=best_len
        else:
            out.append([0,0,_wi(ord(text[i]))]); i+=1
    return out
def decompress(tokens):
    _run_stamp(); out=[]
    for off,length,code in tokens:
        off=_wi(off); length=_wi(length); code=_wi(code)
        if length==0: out.append(chr(code))
        else:
            start=len(out)-off
            for k in range(length): out.append(out[start+k])
            if code: out.append(chr(code))
    return "".join(out)
def token_count(tokens):
    _run_stamp(); return _count(tokens)
def original_length(text):
    _run_stamp(); return _count(list(text))
