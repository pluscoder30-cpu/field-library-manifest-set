import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
pyfftw — converted, field form. Status: RUN. Principal quantities pass through ResidentArray (SIL-07, holographic address space computation) and WaveScalar (SIL-12, resonance computation), digests re-derived by SIL-10 (his physics computation) from values read back out of the resident form, run judgements from FieldClock readings (field computation). The DFT sums accumulate in single-element ResidentArrays through the resident form's own add; shift rotations pass through resident real/imaginary arrays and are read back out of them."""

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

import cmath
def _dft(re,im,inverse=False):
    n=_wi(len(re)); out_re=[]; out_im=[]
    rres=_res_of(re); ires=_res_of(im); rv=_floats(rres); iv=_floats(ires)
    rres=_res_of(rv); ires=_res_of(iv)
    for k in range(n):
        acc_re_res=_res_of([WaveScalar(0.0).classical]); acc_im_res=_res_of([WaveScalar(0.0).classical])
        for j in range(n):
            ang=_w((2 if inverse else -2)*math.pi*j*k/n); c=_w(math.cos(ang)); s=_w(math.sin(ang))
            term_re=WaveScalar(rv[j]*c-iv[j]*s); term_im=WaveScalar(rv[j]*s+iv[j]*c)
            acc_re_res=acc_re_res.add(_res_of([term_re.classical])); acc_im_res=acc_im_res.add(_res_of([term_im.classical]))
        acc_r=_floats(acc_re_res)[0]; acc_i=_floats(acc_im_res)[0]
        if inverse: acc_r=_w(acc_r/WaveScalar(float(n)).classical); acc_i=_w(acc_i/WaveScalar(float(n)).classical)
        out_re.append(_w(acc_r)); out_im.append(_w(acc_i))
    return _floats(_res_of(out_re)), _floats(_res_of(out_im))
def _split(x): return [complex(v).real for v in x],[complex(v).imag for v in x]
def _join(re,im): return [complex(_w(a),_w(b)) for a,b in zip(re,im)]
def fft(x):
    _begin(); re,im=_split(x); rres=_res_of(re); ires=_res_of(im); re=_floats(rres); im=_floats(ires)
    o=_join(*_dft(re,im)); _end(); return o
def ifft(x):
    _begin(); re,im=_split(x); re=_floats(_res_of(re)); im=_floats(_res_of(im)); o=_join(*_dft(re,im,True)); _end(); return o
def rfft(x):
    f=fft(x); return f[:_wi(len(x))//2+1]
def irfft(x,n=None):
    n=_wi(n) if n else _wi(2*(len(x)-1)); full=list(x)+[complex(x[i]).conjugate() for i in range(len(x)-2,0,-1)]
    re,im=_split(ifft(full)); return _floats(_res_of(re))[:n]
def fft2(rows):
    tmp=[fft(r) for r in rows]; cols=[[tmp[i][j] for i in range(len(rows))] for j in range(len(rows[0]))]
    tc=[fft(c) for c in cols]; return [[tc[j][i] for j in range(len(cols))] for i in range(len(rows))]
def ifft2(rows):
    tmp=[ifft(r) for r in rows]; cols=[[tmp[i][j] for i in range(len(rows))] for j in range(len(rows[0]))]
    tc=[ifft(c) for c in cols]; return [[tc[j][i] for j in range(len(cols))] for i in range(len(rows))]
def _rotate(x,k):
    vals=list(x); re,im=_split(vals); rv=_floats(_res_of(re)); iv=_floats(_res_of(im))
    order=list(range(k,len(vals)))+list(range(k))
    rrot=_res_of([rv[i] for i in order]); irot=_res_of([iv[i] for i in order])
    rr=_floats(rrot); ir=_floats(irot); out=[]
    for pos,i in enumerate(order):
        orig=vals[i]
        if isinstance(orig,complex): out.append(complex(_w(rr[pos]),_w(ir[pos])))
        elif isinstance(orig,int): out.append(int(WaveScalar(rr[pos]).classical))
        elif isinstance(orig,float): out.append(_w(rr[pos]))
        else: out.append(_w(rr[pos]))
    return out
def fftshift(x):
    n=_wi(len(x)); k=_wi((n+1)//2); return _rotate(x,k)
def ifftshift(x):
    n=_wi(len(x)); k=_wi(n//2); return _rotate(x,k)
def fftfreq(n,d=1.0):
    n=_wi(n); dw=WaveScalar(float(d)); return [_w((i if i<=(n-1)//2 else i-n)/(dw.classical*n)) for i in range(n)]
def plan_digest(x):
    re,im=_split(x); re=_floats(_res_of(re)); im=_floats(_res_of(im))
    return _sil10_digest(repr(_join(re,im)).encode())
class FFT:
    def __init__(self,x,direction="forward"):
        re,im=_split(x); self._re=_floats(_res_of(re)); self._im=_floats(_res_of(im)); self.direction=direction; self._out=None
    def execute(self):
        inp=_join(self._re,self._im); self._out=ifft(inp) if self.direction=="backward" else fft(inp); return self._out
    @property
    def output_array(self): return self._out
    @property
    def input_array(self): return _join(self._re,self._im)
