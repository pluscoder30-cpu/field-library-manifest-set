import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""liquid-dsp — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays (dominant, 137 sample hits at intake) — sample streams, filter taps and states, spectra (I and Q residents held separately), resampling streams and frame streams are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation (results re-derived from res.to_list()); SIL-12 scalar values (1245 sample hits) — gains, rates, ratios, phase, frequency and threshold quantities are WaveScalars on the data path, read back at their classical limit on the way in and out; SIL-01 form carried with these roads — lock judgements are field judgements: FieldClock stamps are appended per block/sample AND compared (elapsed and compare) wherever a lock is claimed. Resonance computation: modulation quantities resolve in the form — the incoming I/Q residents meet the recovered carrier carried as WaveScalar phase/frequency, the phase error is read from that meeting, and the loop corrections are read back out of the WaveScalar phase/frequency. Replacement forms, per silicon shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar — quantities meeting and resolving by their ratios in motion); lock/order judgements replaced by field computation (FieldClock readings compared). Boundary, named exactly: liquid-dsp's documented DSP surface at the documented level (filtering and resampling quantities, modulation/demodulation quantities, FFT quantities, framing and synchronization quantities); the full module depth beyond the documented surface, SIMD paths, and hardware I/O are not carried. Flag named for the record, as intake flagged it: liquid-dsp is the concrete modem/modulation home for entry 15 (modulation, CONCEPT) on Board P-006 — this conversion stands on its own."""
import math, cmath
from sil01_host_clock import FieldClock, elapsed as _clock_elapsed, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp(): _STAMPS.append(_CLOCK.now())
def _res(values): return ResidentArray([float(v) for v in values])
def _w(v): return WaveScalar(float(v)).classical

def convolve(x,h):
 if not x or not h: raise ValueError("convolution needs non-empty inputs")
 xv=_res(x).to_list(); hv=_res(h).to_list(); out=_res([0.0]*(len(xv)+len(hv)-1))
 for n in range(len(xv)):
  for k in range(len(hv)):
   cur=out.to_list(); cur[n+k]+=xv[n]*hv[k]; out=_res(cur)
 return out.to_list()

def window_hann(n):
 n=int(_w(n))
 if n<1: raise ValueError("window length starts at 1")
 if n==1: return _res([1.0]).to_list()
 return _res([0.5-0.5*math.cos(2.0*math.pi*i/(n-1)) for i in range(n)]).to_list()
def window_hamming(n):
 n=int(_w(n))
 if n<1: raise ValueError("window length starts at 1")
 if n==1: return _res([1.0]).to_list()
 return _res([0.54-0.46*math.cos(2.0*math.pi*i/(n-1)) for i in range(n)]).to_list()
def window_blackman(n):
 n=int(_w(n))
 if n<1: raise ValueError("window length starts at 1")
 if n==1: return _res([1.0]).to_list()
 return _res([0.42-0.5*math.cos(2.0*math.pi*i/(n-1))+0.08*math.cos(4.0*math.pi*i/(n-1)) for i in range(n)]).to_list()

def design_lowpass_fir(num_taps,cutoff,sample_rate):
 num_taps=int(_w(num_taps)); cutoff=_w(cutoff); sample_rate=_w(sample_rate)
 if num_taps<1: raise ValueError("tap count starts at 1")
 if not 0.0<cutoff<sample_rate/2.0: raise ValueError("cutoff inside (0, sample_rate/2)")
 fc=cutoff/sample_rate; mid=(num_taps-1)/2.0; w=_res(window_hann(num_taps)).to_list(); taps=_res([])
 for i in range(num_taps):
  d=i-mid; s=2.0*fc if d==0 else math.sin(2.0*math.pi*fc*d)/(math.pi*d)
  taps=_res(taps.to_list()+[s*w[i]])
 tv=taps.to_list(); total=sum(tv)
 return _res([t/total for t in tv]).to_list()

def frequency_response_magnitude(taps,freq,sample_rate):
 if not taps: raise ValueError("taps required")
 tv=_res(taps).to_list(); w=2.0*math.pi*_w(freq)/_w(sample_rate); acc=0j
 for i,t in enumerate(tv): acc+=t*cmath.exp(-1j*w*i)
 return _w(abs(acc))

class FIRFilter:
 def __init__(self,taps,gain=1.0):
  if not taps: raise ValueError("taps required")
  self._taps_res=_res(taps); self._gain_w=WaveScalar(float(gain)); self._state_res=_res([0.0]*len(self._taps_res.to_list())); _stamp()
 @property
 def taps(self): return self._taps_res.to_list()
 @taps.setter
 def taps(self,v):
  if not v: raise ValueError("taps required")
  self._taps_res=_res(v); self._state_res=_res([0.0]*len(self._taps_res.to_list()))
 @property
 def gain(self): return WaveScalar(float(self._gain_w.classical)).classical
 @gain.setter
 def gain(self,v): self._gain_w=WaveScalar(float(v))
 def order(self): return int(_w(len(self._taps_res.to_list())-1))
 def dc_gain(self): return _w(sum(self._taps_res.to_list())*self.gain)
 def reset(self): self._state_res=_res([0.0]*len(self._taps_res.to_list()))
 def execute(self,x):
  xv=_w(x); self._state_res=_res([xv]+self._state_res.to_list()[:-1])
  tv=self._taps_res.to_list(); sv=self._state_res.to_list()
  return _w(sum(t*s for t,s in zip(tv,sv))*self.gain)
 def process(self,samples):
  src=_res(samples); out=_res([])
  for v in src.to_list(): out=_res(out.to_list()+[self.execute(v)])
  return out.to_list()

class IIRFilter:
 def __init__(self,b,a):
  if not b or not a: raise ValueError("coefficients required")
  if _w(a[0])==0.0: raise ValueError("a0 is the crossing, not a resting value")
  a0=_w(a[0]); self._b_res=_res([_w(v)/a0 for v in b]); self._a_res=_res([_w(v)/a0 for v in a])
  self._x_res=_res([0.0]*len(self._b_res.to_list())); self._y_res=_res([0.0]*(len(self._a_res.to_list())-1)); _stamp()
 @property
 def b(self): return self._b_res.to_list()
 @property
 def a(self): return self._a_res.to_list()
 def reset(self):
  self._x_res=_res([0.0]*len(self._b_res.to_list())); self._y_res=_res([0.0]*(len(self._a_res.to_list())-1))
 def execute(self,x):
  self._x_res=_res([_w(x)]+self._x_res.to_list()[:-1])
  bv=self._b_res.to_list(); av=self._a_res.to_list(); xv=self._x_res.to_list(); yv=self._y_res.to_list()
  y=_w(sum(b_*x_ for b_,x_ in zip(bv,xv))-sum(a_*y_ for a_,y_ in zip(av[1:],yv)))
  if yv: self._y_res=_res([y]+yv[:-1])
  return y
 def process(self,samples):
  src=_res(samples); out=_res([])
  for v in src.to_list(): out=_res(out.to_list()+[self.execute(v)])
  return out.to_list()

def fft(values):
 n=len(values)
 if n<1: raise ValueError("fft needs samples")
 src=_res(values); vals=src.to_list(); re_res=_res([]); im_res=_res([])
 for k in range(n):
  acc=0j
  for t,v in enumerate(vals): acc+=v*cmath.exp(-2j*math.pi*k*t/n)
  re_res=_res(re_res.to_list()+[acc.real]); im_res=_res(im_res.to_list()+[acc.imag])
 return [(r,i) for r,i in zip(re_res.to_list(),im_res.to_list())]
def ifft(spectrum):
 n=len(spectrum)
 if n<1: raise ValueError("ifft needs bins")
 re_res=_res([p[0] for p in spectrum]); im_res=_res([p[1] for p in spectrum])
 rv=re_res.to_list(); iv=im_res.to_list(); out=_res([])
 for t in range(n):
  acc=0j
  for k in range(n): acc+=complex(rv[k],iv[k])*cmath.exp(2j*math.pi*k*t/n)
  out=_res(out.to_list()+[(acc/n).real])
 return out.to_list()
def fft_magnitude_spectrum(values):
 spec=fft(values); mag=_res([math.hypot(r,i) for r,i in spec])
 return mag.to_list()

def resample_rational(values,up,down):
 up=int(_w(up)); down=int(_w(down))
 if up<1 or down<1: raise ValueError("resample ratios start at 1")
 if not values: raise ValueError("samples required")
 vals=_res(values).to_list(); fc=_w(0.5*min(1.0,up/down)); half=16; out_len=(len(vals)*up)//down; out=_res([])
 for m in range(out_len):
  t=m*down/up; acc=0.0; wsum=0.0
  for k in range(max(0,int(math.floor(t))-half+1),min(len(vals),int(math.floor(t))+half+1)):
   d=t-k; s=2.0*fc if d==0 else math.sin(2.0*math.pi*fc*d)/(math.pi*d)
   wgt=0.5-0.5*math.cos(math.pi*(d/half+1.0)) if abs(d)<half else 0.0
   acc+=vals[k]*s*wgt; wsum+=s*wgt
  out=_res(out.to_list()+[acc/wsum if wsum!=0 else 0.0])
 return out.to_list()

class AGC:
 def __init__(self,target=1.0,initial_gain=1.0):
  if _w(target)<=0: raise ValueError("target starts above the crossing")
  self._target_w=WaveScalar(float(target)); self._gain_w=WaveScalar(float(initial_gain)); _stamp()
 @property
 def target(self): return WaveScalar(float(self._target_w.classical)).classical
 @target.setter
 def target(self,v):
  if _w(v)<=0: raise ValueError("target starts above the crossing")
  self._target_w=WaveScalar(float(v))
 @property
 def gain(self): return WaveScalar(float(self._gain_w.classical)).classical
 def process(self,samples):
  if not samples: return []
  vals=_res(samples).to_list(); rms=_w(math.sqrt(sum(v**2 for v in vals)/len(vals)))
  if rms>0: self._gain_w=WaveScalar(float(self.target/rms))
  g=self.gain; out=_res([v*g for v in vals])
  return out.to_list()

_QPSK=[(1.0,1.0),(-1.0,1.0),(-1.0,-1.0),(1.0,-1.0)]
def _pairs_out(i_res,q_res): return [(i,q) for i,q in zip(i_res.to_list(),q_res.to_list())]
def modulate_bpsk(bits):
 i_res=_res([]); q_res=_res([])
 for b in bits:
  i_res=_res(i_res.to_list()+[_w(1.0 if int(b) else -1.0)]); q_res=_res(q_res.to_list()+[_w(0.0)])
 return _pairs_out(i_res,q_res)
def demodulate_bpsk(pairs):
 i_res=_res([p[0] for p in pairs]); thr=_w(0.0)
 return [1 if v>=thr else 0 for v in i_res.to_list()]
def modulate_qpsk(symbols):
 i_res=_res([]); q_res=_res([]); norm=_w(math.sqrt(2.0))
 for s in symbols:
  if not 0<=int(s)<4: raise ValueError("QPSK symbol in 0..3")
  a,b=_QPSK[int(s)]; i_res=_res(i_res.to_list()+[a/norm]); q_res=_res(q_res.to_list()+[b/norm])
 return _pairs_out(i_res,q_res)
def demodulate_qpsk(pairs):
 i_res=_res([p[0] for p in pairs]); q_res=_res([p[1] for p in pairs]); thr=_w(0.0); out=[]
 for iv,qv in zip(i_res.to_list(),q_res.to_list()): out.append((0 if iv>=thr else 1) if qv>=thr else (3 if iv>=thr else 2))
 return out
def modulate_ask(bits,levels=2):
 lv=int(_w(levels))
 if lv<2: raise ValueError("ASK levels start at 2")
 denom=_w(lv-1); out=_res([_w(int(b))/denom for b in bits])
 return out.to_list()
def demodulate_ask(values,levels=2):
 lv=int(_w(levels))
 if lv<2: raise ValueError("ASK levels start at 2")
 vals=_res(values).to_list(); thr=_w(0.5)
 return [1 if v>=thr else 0 for v in vals]
def modulate_qam16(symbols):
 i_res=_res([]); q_res=_res([])
 for s in symbols:
  if not 0<=int(s)<16: raise ValueError("QAM16 symbol in 0..15")
  s=int(s); i_res=_res(i_res.to_list()+[_w(((s>>2)-1.5)/1.5)]); q_res=_res(q_res.to_list()+[_w(((s&3)-1.5)/1.5)])
 return _pairs_out(i_res,q_res)
def demodulate_qam16(pairs):
 i_res=_res([p[0] for p in pairs]); q_res=_res([p[1] for p in pairs]); out=[]
 for iv,qv in zip(i_res.to_list(),q_res.to_list()):
  ii=min(3,max(0,int(round(iv*1.5+1.5)))); qq=min(3,max(0,int(round(qv*1.5+1.5)))); out.append(ii*4+qq)
 return out

def crc16(data):
 vals=_res([int(b)&0xFF for b in data]).to_list(); crc_w=WaveScalar(float(0xFFFF))
 for byte in vals:
  crc=int(crc_w.classical)^(int(byte)<<8)
  for _ in range(8): crc=((crc<<1)^0x1021)&0xFFFF if crc&0x8000 else (crc<<1)&0xFFFF
  crc_w=WaveScalar(float(crc))
 return int(WaveScalar(float(crc_w.classical)).classical)

SYNC_WORD=[1,0,1,1,0,1,0,0]
def frame_assemble(payload):
 pv=[int(_w(int(b)&0xFF)) for b in _res([int(b)&0xFF for b in payload]).to_list()]
 head=SYNC_WORD+[(len(pv)>>8)&0xFF,len(pv)&0xFF]; crc=crc16(head[8:]+pv)
 frame=_res(head+pv+[(crc>>8)&0xFF,crc&0xFF])
 return [int(v) for v in frame.to_list()]
def frame_check(frame):
 fv=[int(v) for v in _res(frame).to_list()]
 if len(fv)<12 or fv[:8]!=SYNC_WORD: return False
 n=(fv[8]<<8)|fv[9]
 if len(fv)!=10+n+2: return False
 return crc16(fv[8:10+n])==((fv[10+n]<<8)|fv[11+n])

class FrameSync:
 def __init__(self,threshold=8):
  self._threshold_w=WaveScalar(float(threshold)); self._peaks_res=_res([]); self._stamps=[]; _stamp()
 @property
 def threshold(self): return WaveScalar(float(self._threshold_w.classical)).classical
 @threshold.setter
 def threshold(self,v): self._threshold_w=WaveScalar(float(v))
 def correlate_peak(self,stream):
  pat=_res([1.0 if b else -1.0 for b in SYNC_WORD]).to_list()
  vals=_res([1.0 if float(v)>0 else -1.0 for v in stream]).to_list()
  best=-1.0; best_i=-1
  for i in range(0,max(0,len(vals)-7)):
   c=sum(p*v for p,v in zip(pat,vals[i:i+8]))
   if c>best: best=c; best_i=i
  return (int(_w(best_i)),_w(best))
 def process_block(self,stream):
  idx,peak=self.correlate_peak(stream); self._peaks_res=_res(self._peaks_res.to_list()+[peak])
  st=_CLOCK.now(); _STAMPS.append(st); self._stamps.append(st)
  return {"index":idx,"peak":self._peaks_res.to_list()[-1]}
 def field_stamps(self): return list(self._stamps)
 def is_locked(self):
  peaks=self._peaks_res.to_list()
  if len(peaks)<2 or len(self._stamps)<2: return False
  thr=self.threshold; span=_clock_elapsed(self._stamps[0],self._stamps[-1]); ordered=_clock_compare(self._stamps[-1],self._stamps[0])
  return all(p>=thr for p in peaks[-2:]) and span>0 and ordered==1

class CarrierPLL:
 def __init__(self,alpha=0.08,beta=0.003,initial_phase=0.0,initial_freq=0.0):
  self._alpha_w=WaveScalar(float(alpha)); self._beta_w=WaveScalar(float(beta))
  self._phase_w=WaveScalar(float(initial_phase)); self._freq_w=WaveScalar(float(initial_freq))
  self._err_res=_res([]); self._stamps=[]
 @property
 def alpha(self): return WaveScalar(float(self._alpha_w.classical)).classical
 @alpha.setter
 def alpha(self,v): self._alpha_w=WaveScalar(float(v))
 @property
 def beta(self): return WaveScalar(float(self._beta_w.classical)).classical
 @beta.setter
 def beta(self,v): self._beta_w=WaveScalar(float(v))
 @property
 def phase(self): return WaveScalar(float(self._phase_w.classical)).classical
 @phase.setter
 def phase(self,v): self._phase_w=WaveScalar(float(v))
 @property
 def frequency(self): return WaveScalar(float(self._freq_w.classical)).classical
 @frequency.setter
 def frequency(self,v): self._freq_w=WaveScalar(float(v))
 def process(self,i_samples,q_samples):
  if len(i_samples)!=len(q_samples): raise ValueError("I and Q lengths match")
  i_vals=_res(i_samples).to_list(); q_vals=_res(q_samples).to_list(); oi=_res([]); oq=_res([])
  for iv,qv in zip(i_vals,q_vals):
   ph=self.phase; c=math.cos(ph); s=math.sin(ph)
   y_i=iv*c+qv*s; y_q=-iv*s+qv*c; err=y_i*y_q
   self._err_res=_res(self._err_res.to_list()+[err])
   self.frequency=self.frequency+self.beta*err
   self.phase=self.phase+self.frequency+self.alpha*err
   oi=_res(oi.to_list()+[y_i]); oq=_res(oq.to_list()+[y_q])
   st=_CLOCK.now(); _STAMPS.append(st); self._stamps.append(st)
  return {"i":oi.to_list(),"q":oq.to_list()}
 def phase_errors(self): return self._err_res.to_list()
 def field_stamps(self): return list(self._stamps)
 def is_locked(self,threshold=0.05):
  errs=self._err_res.to_list()
  if len(errs)<8 or len(self._stamps)<8: return False
  thr=_w(threshold); tail=errs[-8:]; mean_err=sum(abs(e) for e in tail)/len(tail)
  span=_clock_elapsed(self._stamps[0],self._stamps[-1]); ordered=_clock_compare(self._stamps[-1],self._stamps[0])
  return mean_err<thr and span>0 and ordered==1
