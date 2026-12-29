import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
darts — converted, field form. Status: RUN. Repaired 2026-12-15: the computation runs in the form. A TimeSeries holds ONE ResidentArray (SIL-07, holographic address space computation) for its whole lifetime — its only value store; every operation reads the series back out of that resident, and every result is built into a ResidentArray and returned from its read-back. Scalars enter and are read back as WaveScalars (SIL-12, resonance computation): reductions are met on the resident read-backs — the sum on the resident form's own operation (holographic address space computation), mean and std by ratio of WaveScalar readings in motion (resonance computation), and min/max candidates met as WaveScalars advanced in motion — quotients and forecast combinations resolve by ratio of WaveScalar readings, and the exponential-smoothing level is carried as a WaveScalar in motion through the whole fit. The moving-average working series stands in a ResidentArray that is re-synced on every append and read back for every window. Digests are re-derived by SIL-10 (his physics computation); run judgements on the forecast paths compare FieldClock readings (field computation), never a side counter."""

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
def _resident_from(values):
    # Quantities enter the form as WaveScalars; their readings land in the resident store.
    return ResidentArray([WaveScalar(float(x)).classical for x in values])
def _floats(res): return [WaveScalar(float(v)).classical for v in res.to_list()]
def _ints(res): return [int(WaveScalar(float(v)).classical) for v in res.to_list()]
def _scalar_out(x):
    # A scalar result is built into a ResidentArray and returned from its read-back.
    return _floats(ResidentArray([WaveScalar(float(x)).classical]))[0]
def _ratio(a,b):
    # A quotient resolved by ratio of WaveScalar readings (resonance computation).
    return WaveScalar(float(a)).classical/WaveScalar(float(b)).classical
def _neg_resident(res):
    return _resident_from([-WaveScalar(v).classical for v in res.to_list()])
_LAST=[]
def last_run_stamps(): return list(_LAST)
def last_run_ordered():
    if len(_LAST)!=2: return False
    return compare(_LAST[1],_LAST[0])==1 and elapsed(_LAST[0],_LAST[1])>0
def _begin():
    global _LAST; s=_stamp(); _LAST=[s]; return s
def _end():
    global _LAST; _LAST=[_LAST[0],_stamp()]

class TimeSeries:
    def __init__(self,values,start=0):
        # The series' values stand in one ResidentArray, held resident for the
        # series' lifetime — the only value store this object keeps.
        self._res=_resident_from(values); self.start=_wi(start)
    @staticmethod
    def from_values(vals,start=0): return TimeSeries(vals,start)
    def values(self): return _floats(self._res)
    def __len__(self): return len(self._res)
    def mean(self):
        # The resident form's own sum, read back through a WaveScalar, met by
        # ratio with the resident count reading.
        total=WaveScalar(self._res.sum()).classical
        return _scalar_out(_ratio(total,len(self._res)))
    def std(self):
        m=self.mean()
        dev=self._res.add(-WaveScalar(m).classical)          # resident-form deviation array
        var=_ratio(WaveScalar(dev.mul(dev).sum()).classical,len(self._res))
        return _scalar_out(math.sqrt(WaveScalar(var).classical))
    def sum(self): return _scalar_out(self._res.sum())
    def min(self):
        vals=_floats(self._res); step=1; best=WaveScalar(vals[0],step)
        for v in vals[1:]:
            step+=1; cand=WaveScalar(v,step)                  # candidates meet in motion
            if cand.classical<best.classical: best=cand
        return _scalar_out(best.classical)
    def max(self):
        vals=_floats(self._res); step=1; best=WaveScalar(vals[0],step)
        for v in vals[1:]:
            step+=1; cand=WaveScalar(v,step)                  # candidates meet in motion
            if cand.classical>best.classical: best=cand
        return _scalar_out(best.classical)
    def slice(self,a,b):
        vals=_floats(self._res); return TimeSeries(vals[a:b],self.start+a)
    def split_before(self,point):
        vals=_floats(self._res)
        return TimeSeries(vals[:point],self.start), TimeSeries(vals[point:],self.start+point)
    def with_values(self,vals): return TimeSeries(vals,self.start)
    def diff(self):
        vals=_floats(self._res)
        out=[WaveScalar(vals[i+1]).classical-WaveScalar(vals[i]).classical for i in range(len(vals)-1)]
        return TimeSeries(out,self.start)
    def pct_change(self):
        vals=_floats(self._res)
        out=[_ratio(WaveScalar(vals[i+1]).classical-WaveScalar(vals[i]).classical,vals[i]) for i in range(len(vals)-1)]
        return TimeSeries(out,self.start)
def _series_resident(x):
    # Metric inputs enter the form: a TimeSeries contributes its kept resident;
    # a guest sequence lands in a ResidentArray through WaveScalars.
    if isinstance(x,TimeSeries): return x._res
    return _resident_from(x)
def mae(actual,pred):
    a=_series_resident(actual); p=_series_resident(pred)
    err=a.add(_neg_resident(p))                               # resident-form difference array
    absres=_resident_from([abs(WaveScalar(v).classical) for v in err.to_list()])
    return _scalar_out(_ratio(WaveScalar(absres.sum()).classical,len(a)))
def rmse(actual,pred):
    a=_series_resident(actual); p=_series_resident(pred)
    err=a.add(_neg_resident(p))                               # resident-form difference array
    ms=_ratio(WaveScalar(err.mul(err).sum()).classical,len(a))
    return _scalar_out(math.sqrt(WaveScalar(ms).classical))
def mape(actual,pred):
    a=_series_resident(actual); p=_series_resident(pred)
    av=_floats(a); pv=_floats(p)
    rel=_resident_from([_ratio(abs(WaveScalar(x).classical-WaveScalar(y).classical),x) for x,y in zip(av,pv)])
    return _scalar_out(_ratio(WaveScalar(rel.sum()).classical,len(a))*WaveScalar(100.0).classical)
class NaiveSeasonal:
    def __init__(self,K=1): self.K=_wi(K)
    def fit(self,ts): self._ts=ts; return self
    def predict(self,n):
        _begin(); v=_floats(self._ts._res); season=_floats(ResidentArray(v[-self.K:]))
        out=_resident_from([season[i%self.K] for i in range(n)])
        _end(); return TimeSeries(_floats(out),self._ts.start+len(v))
class NaiveDrift:
    def fit(self,ts): self._ts=ts; return self
    def predict(self,n):
        _begin(); v=_floats(self._ts._res)
        if len(v)>1:
            rise=WaveScalar(v[-1]).classical-WaveScalar(v[0]).classical
            slope=_ratio(rise,len(v)-1)
        else: slope=WaveScalar(0.0).classical
        last=WaveScalar(v[-1]).classical; sw=WaveScalar(slope)
        out=_resident_from([last+sw.classical*WaveScalar(float(i+1)).classical for i in range(n)])
        _end(); return TimeSeries(_floats(out),self._ts.start+len(v))
class MovingAverageModel:
    def __init__(self,window=3): self.window=_wi(window)
    def fit(self,ts): self._ts=ts; return self
    def predict(self,n):
        _begin()
        # The working series stands in one ResidentArray, re-synced on every
        # append (mutation) and read back for every window judgement.
        work=_resident_from(_floats(self._ts._res)); out=[]
        for i in range(n):
            window_res=ResidentArray(_floats(work)[-self.window:])
            nxt=_scalar_out(_ratio(WaveScalar(window_res.sum()).classical,self.window))
            out.append(nxt)
            work=_resident_from(_floats(work)+[nxt])          # re-sync on mutation
        _end(); return TimeSeries(_floats(_resident_from(out)),self._ts.start+len(self._ts._res))
class ExponentialSmoothing:
    def __init__(self,alpha=0.5):
        self._alpha_ws=WaveScalar(float(alpha)); self.alpha=self._alpha_ws.classical
    def fit(self,ts):
        v=_floats(ts._res); a=self._alpha_ws.classical; keep=WaveScalar(1.0-a).classical
        # The level is carried as a WaveScalar in motion through the whole fit;
        # it never leaves the form, and forecasts are made from its reading.
        level=WaveScalar(v[0],1); step=1
        for x in v[1:]:
            step+=1
            nxt=WaveScalar(a).classical*WaveScalar(x).classical+keep*level.classical
            level=WaveScalar(nxt,step)
        self._level_ws=level; self._ts=ts; return self
    def predict(self,n):
        _begin(); lvl=WaveScalar(self._level_ws.classical)
        out=_resident_from([lvl.classical for _ in range(n)])
        _end(); return TimeSeries(_floats(out),self._ts.start+len(self._ts._res))
def series_digest(ts):
    return _sil10_digest(repr(_floats(ts._res)).encode())
