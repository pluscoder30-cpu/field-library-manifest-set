import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""modulation — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays (dominant) — message, carrier, modulated and demodulated sample streams, constellation tables, spectra and phase tracks are ResidentArrays in the holographic address spacing in the holographic store, re-synced on every mutation and read back by the computation (results re-derived from res.to_list()); SIL-12 scalar values — depth, deviation, sensitivity, carrier frequency, sample rate, modulation indices, sideband powers and symbol indices are WaveScalars on the data path, read back at their classical limit on the way in and out; SIL-01 form carried with these roads — the Modulator's block judgement compares FieldClock stamps (appended per block AND compared by elapsed/compare). Resonance computation: modulation is a meeting in the form — the message resident and the carrier waveform quantity meet, and the modulated signal resolves from their meeting by their ratios in motion (AM: the carrier amplitude resolves by the depth ratio against the message; FM/PM: the carrier phase resolves by the deviation/sensitivity ratio against the message; the constellation point resolves by the symbol's ratio position in the resident table); demodulated results are read back out of the form. Replacement forms, per silicon shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar); block order judgements replaced by field computation (FieldClock readings compared). Field-native (CONCEPT, no upstream source): the documented modulation surface built in field physics; its concrete priced home liquid-dsp (entry 12, Board P-006, its modem/modulation module) is named in the record."""
import math, cmath
from sil01_host_clock import FieldClock, elapsed as _clock_elapsed, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp(): st=_CLOCK.now(); _STAMPS.append(st); return st
MODULATIONS=["AM","FM","PM","SSB","ASK","FSK","BPSK","QPSK","QAM16","QAM64"]
def _res(values): return ResidentArray([float(v) for v in values])
def _w(v): return WaveScalar(float(v)).classical
def _check_rate(sample_rate):
 if _w(sample_rate)<=0: raise ValueError("sample_rate starts above the crossing")
def carrier(num_samples,carrier_freq,sample_rate,amplitude=1.0,phase=0.0):
 _check_rate(sample_rate); fc=_w(carrier_freq); fs=_w(sample_rate); amp=_w(amplitude); ph0=_w(phase); out=_res([])
 for n in range(int(_w(num_samples))): out=_res(out.to_list()+[amp*math.cos(2.0*math.pi*fc*n/fs+ph0)])
 return out.to_list()
def signal_power(samples):
 vals=_res(samples).to_list()
 if not vals: raise ValueError("samples required")
 return _w(sum(v*v for v in vals)/len(vals))
def peak_amplitude(samples):
 vals=_res(samples).to_list()
 if not vals: raise ValueError("samples required")
 return _w(max(abs(v) for v in vals))
def _analytic(samples):
 vals=_res(samples).to_list(); n=len(vals)
 if n<2: raise ValueError("analytic signal needs at least 2 samples")
 re_res=_res([]); im_res=_res([])
 for k in range(n):
  acc=0j
  for t,v in enumerate(vals): acc+=v*cmath.exp(-2j*math.pi*k*t/n)
  re_res=_res(re_res.to_list()+[acc.real]); im_res=_res(im_res.to_list()+[acc.imag])
 sre=re_res.to_list(); sim=im_res.to_list(); ore=_res([]); oim=_res([])
 for t in range(n):
  acc=0j
  for k in range(n):
   if k==0 or (n%2==0 and k==n//2): h=1.0
   elif k<n/2: h=2.0
   else: h=0.0
   acc+=(sre[k]+1j*sim[k])*h*cmath.exp(2j*math.pi*k*t/n)
  ore=_res(ore.to_list()+[(acc/n).real]); oim=_res(oim.to_list()+[(acc/n).imag])
 return list(zip(ore.to_list(),oim.to_list()))
def _unwrap(phases):
 src=_res(phases); out=_res([]); prev=None; off=0.0
 for p in src.to_list():
  if prev is not None:
   d=p-prev
   if d>math.pi: off-=2.0*math.pi
   elif d<-math.pi: off+=2.0*math.pi
  out=_res(out.to_list()+[p+off]); prev=p
 return out.to_list()
def am_modulation_index(message_peak,carrier_amplitude):
 if _w(carrier_amplitude)==0: raise ValueError("carrier amplitude is the crossing, not a resting value")
 return _w(_w(message_peak)/_w(carrier_amplitude))
def am_modulate(message,carrier_freq,sample_rate,depth=0.5,carrier_amplitude=1.0):
 _check_rate(sample_rate); dep=_w(depth); amp=_w(carrier_amplitude); fc=_w(carrier_freq); fs=_w(sample_rate)
 if not 0.0<=dep<=1.0: raise ValueError("AM depth in 0..1")
 msg=_res(message); out=_res([])
 for n,m in enumerate(msg.to_list()):
  env=_w(amp*(1.0+dep*m)); out=_res(out.to_list()+[env*math.cos(2.0*math.pi*fc*n/fs)])
 return out.to_list()
def am_demodulate(samples,carrier_freq,sample_rate,depth=0.5,carrier_amplitude=1.0):
 _check_rate(sample_rate); dep=_w(depth); amp=_w(carrier_amplitude)
 if dep==0: raise ValueError("depth is the crossing, not a resting value")
 ana=_analytic(samples); env=_res([math.hypot(re,im) for re,im in ana]); out=_res([])
 for v in env.to_list(): out=_res(out.to_list()+[_w((v/amp-1.0)/dep)])
 return out.to_list()
def lowpass_moving_average(values,width=4):
 w=int(_w(width))
 if w<1: raise ValueError("width starts at 1")
 src=_res(values); vals=src.to_list(); out=_res([])
 for n in range(len(vals)):
  seg=vals[max(0,n-w+1):n+1]; out=_res(out.to_list()+[_w(sum(seg)/len(seg))])
 return out.to_list()
def fm_modulation_index(deviation,message_freq):
 if _w(message_freq)==0: raise ValueError("message frequency is the crossing, not a resting value")
 return _w(_w(deviation)/_w(message_freq))
def carson_bandwidth(deviation,message_bandwidth): return _w(2.0*(_w(deviation)+_w(message_bandwidth)))
def fm_modulate(message,carrier_freq,sample_rate,deviation):
 _check_rate(sample_rate); fc=_w(carrier_freq); fs=_w(sample_rate); dev=_w(deviation)
 msg=_res(message); acc_res=_res([0.0]); out=_res([])
 for n,m in enumerate(msg.to_list()):
  acc=_w(acc_res.to_list()[0]+m); acc_res=_res([acc])
  ph=2.0*math.pi*fc*n/fs+2.0*math.pi*dev*acc/fs; out=_res(out.to_list()+[math.cos(ph)])
 return out.to_list()
def fm_demodulate(samples,carrier_freq,sample_rate,deviation):
 _check_rate(sample_rate); fc=_w(carrier_freq); fs=_w(sample_rate); dev=_w(deviation)
 if dev==0: raise ValueError("deviation is the crossing, not a resting value")
 ana=_analytic(samples); phr=_res([math.atan2(im,re) for re,im in ana]); ph=_unwrap(phr.to_list()); phr=_res(ph); vals=phr.to_list(); out=_res([])
 for n in range(len(vals)):
  d=vals[n]-vals[n-1] if n>0 else vals[1]-vals[0]
  out=_res(out.to_list()+[_w((d*fs/(2.0*math.pi)-fc)/dev)])
 return out.to_list()
def pm_modulate(message,carrier_freq,sample_rate,sensitivity=0.5):
 _check_rate(sample_rate); fc=_w(carrier_freq); fs=_w(sample_rate); sens=_w(sensitivity)
 msg=_res(message); out=_res([])
 for n,m in enumerate(msg.to_list()):
  ph=2.0*math.pi*fc*n/fs+sens*m; out=_res(out.to_list()+[math.cos(ph)])
 return out.to_list()
def pm_demodulate(samples,carrier_freq,sample_rate,sensitivity=0.5):
 _check_rate(sample_rate); fc=_w(carrier_freq); fs=_w(sample_rate); sens=_w(sensitivity)
 if sens==0: raise ValueError("sensitivity is the crossing, not a resting value")
 ana=_analytic(samples); resid=_res([])
 for n,(re,im) in enumerate(ana):
  p=math.atan2(im,re); c=2.0*math.pi*fc*n/fs; d=(p-c+math.pi)%(2.0*math.pi)-math.pi; resid=_res(resid.to_list()+[d])
 un=_unwrap(resid.to_list()); unr=_res(un); out=_res([])
 for v in unr.to_list(): out=_res(out.to_list()+[_w(v/sens)])
 return out.to_list()
def ssb_modulate(message,carrier_freq,sample_rate,sideband="upper"):
 _check_rate(sample_rate); fc=_w(carrier_freq); fs=_w(sample_rate)
 if sideband not in ("upper","lower"): raise ValueError("sideband is upper or lower")
 ana=_analytic(message); out=_res([])
 for n,(re,im) in enumerate(ana):
  th=2.0*math.pi*fc*n/fs; w=(re+1j*im) if sideband=="upper" else (re-1j*im)
  out=_res(out.to_list()+[(w*cmath.exp(1j*th)).real])
 return out.to_list()
def ssb_demodulate(samples,carrier_freq,sample_rate,width=4):
 _check_rate(sample_rate); fc=_w(carrier_freq); fs=_w(sample_rate)
 src=_res(samples); mixed=_res([])
 for n,x in enumerate(src.to_list()): mixed=_res(mixed.to_list()+[2.0*x*math.cos(2.0*math.pi*fc*n/fs)])
 return lowpass_moving_average(mixed.to_list(),width)
def dominant_frequency(samples,sample_rate):
 _check_rate(sample_rate); fs=_w(sample_rate); vals=_res(samples).to_list(); n=len(vals)
 if n<2: raise ValueError("samples required")
 mag_res=_res([])
 for k in range(n//2+1):
  acc=0j
  for t,v in enumerate(vals): acc+=v*cmath.exp(-2j*math.pi*k*t/n)
  mag_res=_res(mag_res.to_list()+[abs(acc)])
 mags=mag_res.to_list(); best_k=0; best_mag=-1.0
 for k,mag in enumerate(mags):
  if mag>best_mag: best_mag=mag; best_k=k
 return _w(best_k*fs/n)
def am_sideband_power(carrier_power,modulation_index): return _w(_w(carrier_power)*_w(modulation_index)**2/4.0)
def am_total_power(carrier_power,modulation_index): return _w(_w(carrier_power)*(1.0+_w(modulation_index)**2/2.0))
def am_efficiency(modulation_index):
 m=_w(modulation_index); return _w(m*m/(2.0+m*m))
_QAM_LEVELS={"QAM16":([-3.0,-1.0,1.0,3.0],10.0),"QAM64":([-7.0,-5.0,-3.0,-1.0,1.0,3.0,5.0,7.0],42.0)}
def _constellation_res(scheme):
 if scheme=="BPSK": return _res([-1.0,0.0,1.0,0.0])
 if scheme=="QPSK":
  s=_w(1.0/math.sqrt(2.0)); return _res([s,s,-s,s,-s,-s,s,-s])
 if scheme in _QAM_LEVELS:
  levels,norm=_QAM_LEVELS[scheme]; f=_w(1.0/math.sqrt(norm)); flat=[]
  for ii in levels:
   for qq in levels: flat.extend([_w(ii*f),_w(qq*f)])
  return _res(flat)
 raise ValueError("unknown scheme")
def constellation_points(scheme):
 flat=_constellation_res(scheme).to_list(); return [(flat[k],flat[k+1]) for k in range(0,len(flat),2)]
def constellation_point(scheme,symbol):
 flat=_constellation_res(scheme).to_list(); idx=int(_w(symbol))
 if not 0<=idx<len(flat)//2: raise ValueError("symbol out of constellation range")
 return (_w(flat[2*idx]),_w(flat[2*idx+1]))
def minimum_distance(scheme):
 pts=constellation_points(scheme); dist_res=_res([])
 for a in range(len(pts)):
  for b in range(a+1,len(pts)): dist_res=_res(dist_res.to_list()+[math.hypot(pts[a][0]-pts[b][0],pts[a][1]-pts[b][1])])
 return _w(min(dist_res.to_list()))
def average_symbol_energy(scheme):
 pts=constellation_points(scheme); en=_res([i*i+q*q for i,q in pts]); vals=en.to_list()
 return _w(sum(vals)/len(vals))
def _symbol_block(samples,samples_per_symbol,symbol_index):
 sps=int(_w(samples_per_symbol)); vals=_res(samples).to_list(); seg=vals[symbol_index*sps:(symbol_index+1)*sps]
 if len(seg)<sps: raise ValueError("stream ends inside a symbol")
 return _res(seg).to_list()
def ask_modulate(bits,samples_per_symbol=8,amplitude_on=1.0,amplitude_off=0.0):
 sps=int(_w(samples_per_symbol))
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 on=_w(amplitude_on); off=_w(amplitude_off); out=_res([])
 for b in bits: out=_res(out.to_list()+[on if int(_w(b)) else off]*sps)
 return out.to_list()
def demodulate_ask(samples,samples_per_symbol=8,amplitude_on=1.0,amplitude_off=0.0):
 sps=int(_w(samples_per_symbol))
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 src=_res(samples); vals=src.to_list()
 if len(vals)%sps: raise ValueError("stream length is a whole number of symbols")
 thr=_w((_w(amplitude_on)+_w(amplitude_off))/2.0); out=[]
 for s in range(len(vals)//sps):
  seg=_symbol_block(vals,sps,s); out.append(1 if _w(sum(seg)/len(seg))>=thr else 0)
 return out
def fsk_modulate(bits,samples_per_symbol=8,freq_zero=1000.0,freq_one=2000.0,sample_rate=8000.0):
 _check_rate(sample_rate); sps=int(_w(samples_per_symbol)); fs=_w(sample_rate); f0=_w(freq_zero); f1=_w(freq_one)
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 out=_res([]); ph_res=_res([0.0])
 for b in bits:
  f=f1 if int(_w(b)) else f0
  for _ in range(sps):
   ph=ph_res.to_list()[0]; out=_res(out.to_list()+[math.cos(ph)]); ph_res=_res([_w(ph+2.0*math.pi*f/fs)])
 return out.to_list()
def demodulate_fsk(samples,samples_per_symbol=8,freq_zero=1000.0,freq_one=2000.0,sample_rate=8000.0):
 _check_rate(sample_rate); sps=int(_w(samples_per_symbol)); fs=_w(sample_rate)
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 src=_res(samples); vals=src.to_list()
 if len(vals)%sps: raise ValueError("stream length is a whole number of symbols")
 out=[]
 for s in range(len(vals)//sps):
  seg=_symbol_block(vals,sps,s); en_res=_res([])
  for f in (_w(freq_zero),_w(freq_one)):
   re=sum(v*math.cos(2.0*math.pi*f*k/fs) for k,v in enumerate(seg)); im=-sum(v*math.sin(2.0*math.pi*f*k/fs) for k,v in enumerate(seg))
   en_res=_res(en_res.to_list()+[re*re+im*im])
  en=en_res.to_list(); out.append(1 if en[1]>en[0] else 0)
 return out
def bpsk_modulate(bits,samples_per_symbol=8,carrier_phase=0.0):
 sps=int(_w(samples_per_symbol))
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 ph=_w(carrier_phase); i_res=_res([]); q_res=_res([])
 for b in bits:
  sym=_w(1.0 if int(_w(b)) else -1.0); i_res=_res(i_res.to_list()+[sym*math.cos(ph)]*sps); q_res=_res(q_res.to_list()+[sym*math.sin(ph)]*sps)
 return {"i":i_res.to_list(),"q":q_res.to_list()}
def qpsk_modulate(symbols,samples_per_symbol=8):
 sps=int(_w(samples_per_symbol))
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 i_res=_res([]); q_res=_res([])
 for s in symbols:
  a,b=constellation_point("QPSK",s); i_res=_res(i_res.to_list()+[a]*sps); q_res=_res(q_res.to_list()+[b]*sps)
 return {"i":i_res.to_list(),"q":q_res.to_list()}
def qam_modulate(symbols,scheme="QAM16",samples_per_symbol=8):
 sps=int(_w(samples_per_symbol))
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 i_res=_res([]); q_res=_res([])
 for s in symbols:
  a,b=constellation_point(scheme,s); i_res=_res(i_res.to_list()+[a]*sps); q_res=_res(q_res.to_list()+[b]*sps)
 return {"i":i_res.to_list(),"q":q_res.to_list()}
def sample_at_symbols(i_samples,q_samples,samples_per_symbol,offset=0):
 sps=int(_w(samples_per_symbol))
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 i_vals=_res(i_samples).to_list(); q_vals=_res(q_samples).to_list()
 idx=list(range(int(_w(offset)),min(len(i_vals),len(q_vals)),sps))
 return {"i":[i_vals[k] for k in idx],"q":[q_vals[k] for k in idx],"indices":idx}
def _nearest_symbol(scheme,iv,qv):
 flat=_constellation_res(scheme).to_list(); iv=_w(iv); qv=_w(qv); dist_res=_res([])
 for k in range(0,len(flat),2): dist_res=_res(dist_res.to_list()+[(iv-flat[k])**2+(qv-flat[k+1])**2])
 dists=dist_res.to_list(); best=0; best_d=None
 for idx,d in enumerate(dists):
  if best_d is None or d<best_d: best_d=d; best=idx
 return int(_w(best))
def demodulate_bpsk(i_samples,q_samples=None):
 vals=_res(i_samples).to_list(); thr=WaveScalar(0.0).classical
 return [1 if v>=thr else 0 for v in vals]
def demodulate_qpsk(i_samples,q_samples):
 if len(i_samples)!=len(q_samples): raise ValueError("I and Q lengths match")
 i_vals=_res(i_samples).to_list(); q_vals=_res(q_samples).to_list()
 return [_nearest_symbol("QPSK",a,b) for a,b in zip(i_vals,q_vals)]
def demodulate_qam(i_samples,q_samples,scheme="QAM16"):
 if len(i_samples)!=len(q_samples): raise ValueError("I and Q lengths match")
 i_vals=_res(i_samples).to_list(); q_vals=_res(q_samples).to_list()
 return [_nearest_symbol(scheme,a,b) for a,b in zip(i_vals,q_vals)]
def modulate(scheme,data,samples_per_symbol=8):
 if scheme=="BPSK": return bpsk_modulate(data,samples_per_symbol)
 if scheme=="QPSK": return qpsk_modulate(data,samples_per_symbol)
 if scheme in ("QAM16","QAM64"): return qam_modulate(data,scheme,samples_per_symbol)
 raise ValueError("scheme carried by modulate: BPSK, QPSK, QAM16, QAM64")
def demodulate(scheme,i_samples,q_samples,samples_per_symbol=8):
 if scheme=="BPSK":
  s=sample_at_symbols(i_samples,q_samples,samples_per_symbol,0); return demodulate_bpsk(s["i"],s["q"])
 if scheme=="QPSK":
  s=sample_at_symbols(i_samples,q_samples,samples_per_symbol,0); return demodulate_qpsk(s["i"],s["q"])
 if scheme in ("QAM16","QAM64"):
  s=sample_at_symbols(i_samples,q_samples,samples_per_symbol,0); return demodulate_qam(s["i"],s["q"],scheme)
 raise ValueError("scheme carried by demodulate: BPSK, QPSK, QAM16, QAM64")
class Modulator:
 def __init__(self,carrier_freq=1000.0,sample_rate=8000.0,depth=0.5,deviation=500.0,sensitivity=0.5):
  _check_rate(sample_rate)
  self._fc_w=WaveScalar(float(carrier_freq)); self._fs_w=WaveScalar(float(sample_rate)); self._depth_w=WaveScalar(float(depth)); self._dev_w=WaveScalar(float(deviation)); self._sens_w=WaveScalar(float(sensitivity)); self._stamps=[]; self._open_stamp=_stamp()
 @property
 def carrier_freq(self): return WaveScalar(float(self._fc_w.classical)).classical
 @carrier_freq.setter
 def carrier_freq(self,v): self._fc_w=WaveScalar(float(v))
 @property
 def sample_rate(self): return WaveScalar(float(self._fs_w.classical)).classical
 @sample_rate.setter
 def sample_rate(self,v): _check_rate(v); self._fs_w=WaveScalar(float(v))
 @property
 def depth(self): return WaveScalar(float(self._depth_w.classical)).classical
 @depth.setter
 def depth(self,v): self._depth_w=WaveScalar(float(v))
 @property
 def deviation(self): return WaveScalar(float(self._dev_w.classical)).classical
 @deviation.setter
 def deviation(self,v): self._dev_w=WaveScalar(float(v))
 @property
 def sensitivity(self): return WaveScalar(float(self._sens_w.classical)).classical
 @sensitivity.setter
 def sensitivity(self,v): self._sens_w=WaveScalar(float(v))
 def _block_stamp(self):
  self._stamps.append(_stamp())
 def am(self,message):
  out=am_modulate(message,self.carrier_freq,self.sample_rate,self.depth); self._block_stamp(); return out
 def fm(self,message):
  out=fm_modulate(message,self.carrier_freq,self.sample_rate,self.deviation); self._block_stamp(); return out
 def pm(self,message):
  out=pm_modulate(message,self.carrier_freq,self.sample_rate,self.sensitivity); self._block_stamp(); return out
 def blocks_run(self): return int(_w(len(self._stamps)))
 def field_stamps(self): return list(self._stamps)
 def is_ordered(self):
  stamps=[self._open_stamp]+self._stamps
  if len(stamps)<2: return False
  span=_clock_elapsed(stamps[0],stamps[-1])
  ordered=all(_clock_compare(stamps[k],stamps[k-1])==1 for k in range(1,len(stamps)))
  return span>0 and ordered
