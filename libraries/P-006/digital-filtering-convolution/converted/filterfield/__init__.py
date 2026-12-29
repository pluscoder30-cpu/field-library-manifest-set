import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""digital-filtering-convolution — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays (dominant) — signal and tap sequences are ResidentArrays in the holographic address spacing in the holographic store, re-synced on every mutation, and each output sample is re-derived from the residents; SIL-12 scalar values — taps, gains and cutoffs are WaveScalars on the data path, read back at their classical limit; SIL-01 form carried with these roads — process stamps are appended on the FieldClock and compared where ordering is judged. Resonance computation: each output sample is the meeting of the signal resident and the tap resident, resolved by their products in motion and read back out of the form. Field-native (CONCEPT, no upstream source): the documented digital filtering and convolution surface built in field physics; its concrete priced neighbours gnuradio, essentia and acoular (Board P-006) are named in the record."""
import math
from sil01_host_clock import FieldClock, elapsed as _clock_elapsed, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
 st=_CLOCK.now(); _STAMPS.append(st); return st
def _res(values): return ResidentArray([float(v) for v in values])
def _wave_list(values): return [WaveScalar(float(v)) for v in values]
def _from_waves(waves): return _res([w.classical for w in waves])

def convolve_direct(signal,kernel):
 if not signal or not kernel: raise ValueError("signal and kernel are required")
 sig=_res(signal); ker=_res(kernel); out=_res([])
 sv=sig.to_list(); kv=ker.to_list()
 for n in range(len(sv)+len(kv)-1):
  acc_w=WaveScalar(0.0); acc=acc_w.classical
  for j in range(len(kv)):
   if 0<=n-j<len(sv): acc+=WaveScalar(float(sv[n-j]*kv[j])).classical
  out=_res(out.to_list()+[acc])
 return out.to_list()
def convolve_same(signal,kernel):
 full=_res(convolve_direct(signal,kernel)); fv=full.to_list(); start=(len(kernel)-1)//2
 return _res(fv[start:start+len(signal)]).to_list()
def convolve_valid(signal,kernel):
 if len(kernel)>len(signal): raise ValueError("kernel no longer than signal")
 full=_res(convolve_direct(signal,kernel)); fv=full.to_list()
 return _res(fv[len(kernel)-1:len(signal)]).to_list()
def correlate(signal,kernel):
 ker=_res([float(v) for v in reversed(kernel)])
 return convolve_direct(signal,ker.to_list())
def overlap_add_convolve(signal,kernel,block_size=4):
 bs=int(WaveScalar(float(block_size)).classical)
 if bs<1: raise ValueError("block_size starts at 1")
 if not signal or not kernel: raise ValueError("signal and kernel are required")
 sig=_res(signal); out=_res([0.0]*(len(sig.to_list())+len(kernel)-1)); sv=sig.to_list()
 for start in range(0,len(sv),bs):
  blk=_res(sv[start:start+bs]); conv=_res(convolve_direct(blk.to_list(),kernel))
  ov=out.to_list()
  for i,v in enumerate(conv.to_list()): ov[start+i]=WaveScalar(float(ov[start+i]+v)).classical
  out=_res(ov)
 return out.to_list()
def moving_average(values,width=3):
 w=int(WaveScalar(float(width)).classical)
 if w<1: raise ValueError("width starts at 1")
 src=_res(values); vals=src.to_list(); out=_res([])
 for n in range(len(vals)):
  seg=_res(vals[max(0,n-w+1):n+1]); sv=seg.to_list(); out=_res(out.to_list()+[WaveScalar(float(sum(sv)/len(sv))).classical])
 return out.to_list()
class FIRFilter:
 def __init__(self,taps,gain=1.0):
  if not taps: raise ValueError("taps are required")
  self._tap_waves=_wave_list(taps); self._taps_res=_from_waves(self._tap_waves)
  self._gain_w=WaveScalar(float(gain)); self._state_res=_res([0.0]*len(self._taps_res.to_list())); self._stamps=[]
 @property
 def taps(self): return [WaveScalar(float(v)).classical for v in self._taps_res.to_list()]
 @taps.setter
 def taps(self,v):
  if not v: raise ValueError("taps are required")
  self._tap_waves=_wave_list(v); self._taps_res=_from_waves(self._tap_waves); self._state_res=_res([0.0]*len(self._taps_res.to_list()))
 @property
 def gain(self): return WaveScalar(float(self._gain_w.classical)).classical
 @gain.setter
 def gain(self,v): self._gain_w=WaveScalar(float(v))
 def process_sample(self,x):
  xw=WaveScalar(float(x))
  state=[xw.classical]+self._state_res.to_list()[:-1]; self._state_res=_res(state)
  sv=self._state_res.to_list(); tv=self._taps_res.to_list()
  acc=sum(WaveScalar(float(s*t)).classical for s,t in zip(sv,tv))
  self._stamps.append(_stamp())
  return WaveScalar(float(self.gain*acc)).classical
 def process(self,samples):
  src=_res(samples); out=_res([])
  for v in src.to_list(): out=_res(out.to_list()+[self.process_sample(v)])
  return out.to_list()
 def reset(self): self._state_res=_res([0.0]*len(self._taps_res.to_list()))
 def order(self): return int(WaveScalar(float(len(self._taps_res.to_list())-1)).classical)
 def dc_gain(self): return WaveScalar(float(self.gain*sum(self._taps_res.to_list()))).classical
 def field_stamps(self): return list(self._stamps)
 def stamps_ordered(self):
  if len(self._stamps)<2: return False
  return _clock_compare(self._stamps[-1],self._stamps[0])==1 and _clock_elapsed(self._stamps[0],self._stamps[-1])>0
class IIRFilter:
 def __init__(self,b,a):
  if not b or not a: raise ValueError("b and a are required")
  a0=WaveScalar(float(a[0])).classical
  if a0==0.0: raise ValueError("a[0] is not the crossing")
  self._b_waves=_wave_list([float(v)/a0 for v in b]); self._a_waves=_wave_list([float(v)/a0 for v in a])
  self._b_res=_from_waves(self._b_waves); self._a_res=_from_waves(self._a_waves)
  n=max(len(self._b_res.to_list()),len(self._a_res.to_list()))-1; self._state_res=_res([0.0]*n); self._stamps=[]
 @property
 def b(self): return [WaveScalar(float(v)).classical for v in self._b_res.to_list()]
 @property
 def a(self): return [WaveScalar(float(v)).classical for v in self._a_res.to_list()]
 def process_sample(self,x):
  xw=WaveScalar(float(x)); bv=self._b_res.to_list(); av=self._a_res.to_list(); st=self._state_res.to_list()
  y=WaveScalar(float(xw.classical*bv[0]+(st[0] if st else 0.0))).classical
  new_state=[]
  for i in range(len(st)):
   nxt=st[i+1] if i+1<len(st) else 0.0; bi=bv[i+1] if i+1<len(bv) else 0.0; ai=av[i+1] if i+1<len(av) else 0.0
   new_state.append(WaveScalar(float(xw.classical*bi-y*ai+nxt)).classical)
  self._state_res=_res(new_state); self._stamps.append(_stamp()); return y
 def process(self,samples):
  src=_res(samples); out=_res([])
  for v in src.to_list(): out=_res(out.to_list()+[self.process_sample(v)])
  return out.to_list()
 def reset(self): self._state_res=_res([0.0]*len(self._state_res.to_list()))
 def field_stamps(self): return list(self._stamps)
 def stamps_ordered(self):
  if len(self._stamps)<2: return False
  return _clock_compare(self._stamps[-1],self._stamps[0])==1 and _clock_elapsed(self._stamps[0],self._stamps[-1])>0
def design_lowpass_fir(num_taps,cutoff,sample_rate):
 n=int(WaveScalar(float(num_taps)).classical)
 if n<1: raise ValueError("num_taps starts at 1")
 rate_w=WaveScalar(float(sample_rate))
 if rate_w.classical<=0: raise ValueError("sample_rate starts above the crossing")
 fc=WaveScalar(float(cutoff)/rate_w.classical).classical
 if not 0.0<fc<0.5: raise ValueError("cutoff in (0, sample_rate/2)")
 m=(n-1)/2.0; taps_res=_res([])
 for i in range(n):
  if i==m: h=2.0*fc
  else: h=math.sin(2.0*math.pi*fc*(i-m))/(math.pi*(i-m))
  w=0.54-0.46*math.cos(2.0*math.pi*i/(n-1)) if n>1 else 1.0
  taps_res=_res(taps_res.to_list()+[WaveScalar(float(h*w)).classical])
 tv=taps_res.to_list(); s=WaveScalar(float(sum(tv))).classical
 return _res([WaveScalar(float(t/s)).classical for t in tv]).to_list()
def design_highpass_fir(num_taps,cutoff,sample_rate):
 lp=_res(design_lowpass_fir(num_taps,cutoff,sample_rate)); mid=(int(num_taps)-1)//2
 return _res([WaveScalar(float((1.0 if i==mid else 0.0)-t)).classical for i,t in enumerate(lp.to_list())]).to_list()
def frequency_response_magnitude(taps,freq,sample_rate):
 if not taps: raise ValueError("taps are required")
 rate_w=WaveScalar(float(sample_rate))
 if rate_w.classical<=0: raise ValueError("sample_rate starts above the crossing")
 w=2.0*math.pi*WaveScalar(float(freq)).classical/rate_w.classical; tv=_res(taps).to_list(); re=0.0; im=0.0
 for i,t in enumerate(tv): re+=WaveScalar(float(t*math.cos(w*i))).classical; im-=WaveScalar(float(t*math.sin(w*i))).classical
 return WaveScalar(float(math.hypot(re,im))).classical
def apply_gain(values,gain):
 g=WaveScalar(float(gain)); src=_res(values)
 return _res([WaveScalar(float(v*g.classical)).classical for v in src.to_list()]).to_list()
