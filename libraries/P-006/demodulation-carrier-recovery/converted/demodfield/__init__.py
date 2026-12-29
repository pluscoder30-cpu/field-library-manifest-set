import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""demodulation-carrier-recovery — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays (dominant) — sample streams are ResidentArrays in the holographic address spacing in the holographic store, re-synced on every mutation and read back by the computation; SIL-12 scalar values — carrier phase, frequency, gains and thresholds are WaveScalars, read back at their classical limit; SIL-01 — lock judgements compare FieldClock stamps. Resonance computation: the incoming signal and the recovered carrier meet as waveform quantities in the form — derotation by the WaveScalar carrier phase, the Costas phase error read from the meeting of the derotated I and Q residents, and the loop corrections read back out of the WaveScalar phase/frequency. Field-native (CONCEPT, no upstream source): the documented demodulation/carrier-recovery surface built in field physics; its concrete priced neighbour gnuradio (entry 8, Board P-006) is named in the record."""
import math
from sil01_host_clock import FieldClock, elapsed as _clock_elapsed, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp(): st=_CLOCK.now(); _STAMPS.append(st); return st
MODULATIONS=["BPSK","QPSK"]
def _res(values): return ResidentArray([float(v) for v in values])
def mix_to_baseband(samples,carrier_freq,sample_rate):
 if float(WaveScalar(float(sample_rate)).classical)<=0: raise ValueError("sample_rate starts above the crossing")
 freq_w=WaveScalar(float(carrier_freq)); rate_w=WaveScalar(float(sample_rate))
 src=_res(samples); vals=src.to_list()
 i_res=_res([]); q_res=_res([])
 for n,x in enumerate(vals):
  ph=2.0*math.pi*freq_w.classical*n/rate_w.classical
  i_res=_res(i_res.to_list()+[x*math.cos(ph)]); q_res=_res(q_res.to_list()+[-x*math.sin(ph)])
 return {"i":i_res.to_list(),"q":q_res.to_list()}
def lowpass_moving_average(values,width=4):
 w=int(WaveScalar(float(width)).classical)
 if w<1: raise ValueError("width starts at 1")
 src=_res(values); vals=src.to_list(); out=_res([])
 for n in range(len(vals)):
  seg=vals[max(0,n-w+1):n+1]; out=_res(out.to_list()+[sum(seg)/len(seg)])
 return out.to_list()
def bpsk_modulate(bits,samples_per_symbol=8,carrier_phase=0.0,freq_offset=0.0):
 sps=int(WaveScalar(float(samples_per_symbol)).classical)
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 phase_w=WaveScalar(float(carrier_phase)); foff_w=WaveScalar(float(freq_offset))
 i_res=_res([]); q_res=_res([])
 for idx,b in enumerate(bits):
  sym=1.0 if int(b) else -1.0
  for k in range(sps):
   n=idx*sps+k; ph=phase_w.classical+2.0*math.pi*foff_w.classical*n
   i_res=_res(i_res.to_list()+[sym*math.cos(ph)]); q_res=_res(q_res.to_list()+[sym*math.sin(ph)])
 return {"i":i_res.to_list(),"q":q_res.to_list()}
def qpsk_modulate(symbols,samples_per_symbol=8,carrier_phase=0.0,freq_offset=0.0):
 sps=int(WaveScalar(float(samples_per_symbol)).classical)
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 pts=[(1.0,1.0),(-1.0,1.0),(-1.0,-1.0),(1.0,-1.0)]
 phase_w=WaveScalar(float(carrier_phase)); foff_w=WaveScalar(float(freq_offset))
 i_res=_res([]); q_res=_res([])
 for idx,s in enumerate(symbols):
  if not 0<=int(s)<4: raise ValueError("QPSK symbol in 0..3")
  a,b=pts[int(s)]; a/=math.sqrt(2.0); b/=math.sqrt(2.0)
  for k in range(sps):
   n=idx*sps+k; ph=phase_w.classical+2.0*math.pi*foff_w.classical*n; c=math.cos(ph); sn=math.sin(ph)
   i_res=_res(i_res.to_list()+[a*c-b*sn]); q_res=_res(q_res.to_list()+[a*sn+b*c])
 return {"i":i_res.to_list(),"q":q_res.to_list()}
class CarrierRecovery:
 def __init__(self,alpha=0.08,beta=0.003,initial_phase=0.0,initial_freq=0.0):
  self._alpha_w=WaveScalar(float(alpha)); self._beta_w=WaveScalar(float(beta))
  self._phase_w=WaveScalar(float(initial_phase)); self._freq_w=WaveScalar(float(initial_freq))
  self._i_res=_res([]); self._q_res=_res([]); self._err_res=_res([]); self._stamps=[]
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
  self._i_res=_res(i_samples); self._q_res=_res(q_samples)
  i_vals=self._i_res.to_list(); q_vals=self._q_res.to_list()
  oi=_res([]); oq=_res([])
  for iv,qv in zip(i_vals,q_vals):
   ph=self.phase; c=math.cos(ph); s=math.sin(ph)
   y_i=iv*c+qv*s; y_q=-iv*s+qv*c
   err=y_i*y_q
   self._err_res=_res(self._err_res.to_list()+[err])
   self.frequency=self.frequency+self.beta*err
   self.phase=self.phase+self.frequency+self.alpha*err
   oi=_res(oi.to_list()+[y_i]); oq=_res(oq.to_list()+[y_q])
   self._stamps.append(_stamp())
  return {"i":oi.to_list(),"q":oq.to_list()}
 def phase_errors(self): return self._err_res.to_list()
 def field_stamps(self): return list(self._stamps)
 def is_locked(self,threshold=0.05):
  errs=self._err_res.to_list()
  if len(errs)<8 or len(self._stamps)<8: return False
  thr=WaveScalar(float(threshold)).classical
  tail=errs[-8:]; mean_err=sum(abs(e) for e in tail)/len(tail)
  span=_clock_elapsed(self._stamps[0],self._stamps[-1])
  ordered=_clock_compare(self._stamps[-1],self._stamps[0])
  return mean_err<thr and span>0 and ordered==1
def costas_recover(i_samples,q_samples,alpha=0.08,beta=0.003):
 r=CarrierRecovery(alpha,beta); out=r.process(i_samples,q_samples)
 return {"i":out["i"],"q":out["q"],"phase":r.phase,"frequency":r.frequency,"locked":r.is_locked(),"errors":r.phase_errors()}
def estimate_phase_offset(i_samples,q_samples):
 if len(i_samples)!=len(q_samples) or not i_samples: raise ValueError("samples required")
 i_vals=_res(i_samples).to_list(); q_vals=_res(q_samples).to_list()
 sr=0.0; si=0.0
 for iv,qv in zip(i_vals,q_vals):
  sr+=iv*iv-qv*qv; si+=2.0*iv*qv
 return WaveScalar(float(0.5*math.atan2(si,sr))).classical
def demodulate_bpsk(i_samples,q_samples=None):
 vals=_res(i_samples).to_list(); thr=WaveScalar(0.0).classical
 return [1 if v>=thr else 0 for v in vals]
def demodulate_qpsk(i_samples,q_samples):
 if len(i_samples)!=len(q_samples): raise ValueError("I and Q lengths match")
 i_vals=_res(i_samples).to_list(); q_vals=_res(q_samples).to_list(); thr=WaveScalar(0.0).classical
 out=[]
 for iv,qv in zip(i_vals,q_vals): out.append((0 if iv>=thr else 1) if qv>=thr else (3 if iv>=thr else 2))
 return out
def sample_at_symbols(i_samples,q_samples,samples_per_symbol,offset=0):
 sps=int(WaveScalar(float(samples_per_symbol)).classical)
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 i_vals=_res(i_samples).to_list(); q_vals=_res(q_samples).to_list()
 idx=list(range(int(offset),min(len(i_vals),len(q_vals)),sps))
 return {"i":[i_vals[k] for k in idx],"q":[q_vals[k] for k in idx],"indices":idx}
def estimate_timing_offset(i_samples,q_samples,samples_per_symbol):
 sps=int(WaveScalar(float(samples_per_symbol)).classical)
 if sps<1: raise ValueError("samples_per_symbol starts at 1")
 i_vals=_res(i_samples).to_list(); q_vals=_res(q_samples).to_list()
 energies=_res([])
 for off in range(sps):
  e=0.0
  for k in range(off,min(len(i_vals),len(q_vals)),sps): e+=i_vals[k]**2+q_vals[k]**2
  energies=_res(energies.to_list()+[e])
 ev=energies.to_list(); best=0; best_e=-1.0
 for off,e in enumerate(ev):
  if e>best_e: best_e=e; best=off
 return int(WaveScalar(float(best)).classical)
def symbol_timing_recover(i_samples,q_samples,samples_per_symbol):
 off=estimate_timing_offset(i_samples,q_samples,samples_per_symbol)
 s=sample_at_symbols(i_samples,q_samples,samples_per_symbol,off)
 return {"offset":off,"i":s["i"],"q":s["q"],"indices":s["indices"]}
def demodulate_stream(i_samples,q_samples,samples_per_symbol=8,alpha=0.08,beta=0.003):
 rec=costas_recover(i_samples,q_samples,alpha,beta)
 timed=symbol_timing_recover(rec["i"],rec["q"],samples_per_symbol)
 bits=demodulate_bpsk(timed["i"],timed["q"])
 return {"bits":bits,"locked":rec["locked"],"phase":rec["phase"],"frequency":rec["frequency"],"timing_offset":timed["offset"],"symbols_i":timed["i"],"symbols_q":timed["q"]}
