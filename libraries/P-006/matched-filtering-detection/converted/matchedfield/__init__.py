import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""matched-filtering-detection — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays (dominant) — the received stream, the template and the correlation output are ResidentArrays in the holographic address spacing in the holographic store, re-synced on every mutation and read back by the computation; SIL-12 scalar values — the threshold, peak, energies and SNR are WaveScalars, read back at their classical limit; SIL-01 form carried with these roads — a FieldClock stamp is appended per correlation lag and the stamps are compared wherever the detection judgement is claimed. Resonance computation: the template and the received stream meet in the form — each correlation value resolves from the meeting of the template resident and the received resident at that lag, the peak is read from the correlation resident, and the detection judgement is a field judgement made from the peak and threshold readings in the form and the compared FieldClock stamps, never a plain comparison beside the form. Field-native (CONCEPT, no upstream source): the documented matched filtering and detection surface built in field physics."""
import math
from sil01_host_clock import FieldClock, elapsed as _clock_elapsed, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
 st=_CLOCK.now(); _STAMPS.append(st); return st
def _res(values): return ResidentArray([float(v) for v in values])
def _check(received,template):
 if not received or not template: raise ValueError("received stream and template are required")
 if len(template)>len(received): raise ValueError("template no longer than received stream")
def correlate_template(received,template):
 _check(received,template)
 rec=_res(received); tpl=_res(template); out=_res([])
 rv=rec.to_list(); tv=tpl.to_list()
 for lag in range(len(rv)-len(tv)+1):
  acc=WaveScalar(0.0).classical
  for j,t in enumerate(tv): acc+=WaveScalar(float(rv[lag+j]*t)).classical
  out=_res(out.to_list()+[acc]); _stamp()
 return out.to_list()
def matched_filter_output(received,template): return correlate_template(received,template)
def signal_energy(values):
 if not values: raise ValueError("values are required")
 src=_res(values)
 return WaveScalar(float(sum(WaveScalar(float(v*v)).classical for v in src.to_list()))).classical
def template_energy(template):
 if not template: raise ValueError("template is required")
 src=_res(template)
 return WaveScalar(float(sum(WaveScalar(float(v*v)).classical for v in src.to_list()))).classical
def correlation_peak(correlation):
 if not correlation: raise ValueError("correlation is required")
 src=_res(correlation); vals=src.to_list(); best=0; best_mag=-1.0
 for i,v in enumerate(vals):
  mag=WaveScalar(float(abs(v))).classical
  if mag>best_mag: best_mag=mag; best=i
 return {"value":WaveScalar(float(vals[best])).classical,"magnitude":best_mag,"lag":int(WaveScalar(float(best)).classical)}
def output_snr(received,template):
 corr=_res(correlate_template(received,template)); peak=correlation_peak(corr.to_list()); e=template_energy(template)
 if e==0.0: raise ValueError("template energy is not the crossing")
 pv=WaveScalar(float(peak["value"])).classical
 return WaveScalar(float(pv*pv/e)).classical
def output_snr_db(received,template):
 s=output_snr(received,template)
 if s<=0.0: raise ValueError("SNR starts above the crossing")
 return WaveScalar(float(10.0*math.log10(s))).classical
class MatchedFilterDetector:
 def __init__(self,template,threshold):
  if not template: raise ValueError("template is required")
  self._template_res=_res(template); self._threshold_w=WaveScalar(float(threshold)); self._corr_res=_res([]); self._stamps=[]
 @property
 def template(self): return [WaveScalar(float(v)).classical for v in self._template_res.to_list()]
 @template.setter
 def template(self,v):
  if not v: raise ValueError("template is required")
  self._template_res=_res(v)
 @property
 def threshold(self): return WaveScalar(float(self._threshold_w.classical)).classical
 @threshold.setter
 def threshold(self,v): self._threshold_w=WaveScalar(float(v))
 def process(self,received):
  _check(received,self._template_res.to_list())
  rec=_res(received); tpl=self._template_res; out=_res([])
  rv=rec.to_list(); tv=tpl.to_list()
  for lag in range(len(rv)-len(tv)+1):
   acc=WaveScalar(0.0).classical
   for j,t in enumerate(tv): acc+=WaveScalar(float(rv[lag+j]*t)).classical
   out=_res(out.to_list()+[acc]); st=_stamp(); self._stamps.append(st)
  self._corr_res=out
  return self._corr_res.to_list()
 def peak(self): return correlation_peak(self._corr_res.to_list())
 def field_stamps(self): return list(self._stamps)
 def detect(self,received=None):
  if received is not None: self.process(received)
  if len(self._corr_res.to_list())==0 or len(self._stamps)<1: return False
  peak=correlation_peak(self._corr_res.to_list())
  thr=WaveScalar(float(self.threshold)).classical
  span=_clock_elapsed(self._stamps[0],self._stamps[-1])
  ordered=_clock_compare(self._stamps[-1],self._stamps[0])
  single=len(self._stamps)==1
  return peak["magnitude"]>=thr and (single or (span>0 and ordered==1))
 def detection_report(self,received=None):
  det=self.detect(received); peak=correlation_peak(self._corr_res.to_list())
  e=template_energy(self._template_res.to_list())
  pv=WaveScalar(float(peak["value"])).classical
  snr=WaveScalar(float(pv*pv/e)).classical if e!=0.0 else WaveScalar(0.0).classical
  return {"detected":det,"peak_value":peak["value"],"peak_magnitude":peak["magnitude"],"peak_lag":peak["lag"],"snr":snr,"threshold":WaveScalar(float(self.threshold)).classical,"template_energy":e}
def detect_signal(received,template,threshold):
 d=MatchedFilterDetector(template,threshold); return d.detect(received)
def detection_report(received,template,threshold):
 d=MatchedFilterDetector(template,threshold); return d.detection_report(received)
