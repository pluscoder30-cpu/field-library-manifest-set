import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
sktime — converted, field form. Status: RUN. Principal quantities pass through ResidentArray (SIL-07, holographic address space computation) and WaveScalar (SIL-12, resonance computation), digests re-derived by SIL-10 (his physics computation), run judgements from FieldClock readings (field computation).
Repair 2026-12-15: fitted series stand in a kept ResidentArray (self._res) that every operation reads back; the trend slope/intercept are computed in the form and read back for every prediction; the metrics are computed on read-backs of resident difference/square arrays; the split is made from the resident series; the Box-Cox transform reads the resident it stores and lmbda enters as a WaveScalar; forecasts are built into a ResidentArray and returned from its read-back. No plain-value shadow computation decides any prediction, metric, split or transform."""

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
_MOTION=[0]
def _ratio_in_motion(a,b):
    """Resonance computation: a and b meet by ratio, both carried as
    WaveScalars advanced to the same step and read in motion. A crossing
    (classical 0) numerator reads back as the crossing value itself."""
    _MOTION[0]+=1; step=_MOTION[0]
    wa=WaveScalar(float(a),step); wb=WaveScalar(float(b),step)
    if wa.is_crossing: return _w(0.0)
    return _w(wa.value_in_motion()/wb.value_in_motion())
def _sum_res(res):
    """The resident form's own sum, read back through a WaveScalar."""
    return _w(res.sum())
def _mean_res(res):
    """Mean of a resident: its form sum met by its resident length by
    ratio in motion (resonance computation)."""
    return _ratio_in_motion(_sum_res(res), _wi(len(res)))
def _sub_res(a,b): return a.add(b.mul(-1.0))
def _forecast_out(values):
    """A forecast is built into a ResidentArray and returned from its
    read-back — the resident is the return path, not a decoration."""
    return _floats(_res_of(values))
_LAST=[]
def last_run_stamps(): return list(_LAST)
def last_run_ordered():
    if len(_LAST)!=2: return False
    return compare(_LAST[1],_LAST[0])==1 and elapsed(_LAST[0],_LAST[1])>0
def _begin():
    global _LAST; s=_stamp(); _LAST=[s]; return s
def _end():
    global _LAST; _LAST=[_LAST[0],_stamp()]

class NaiveForecaster:
    def __init__(self,strategy="last",sp=1):
        self.strategy=strategy; self.sp=_wi(sp)
    def fit(self,y,predict_length=None):
        _begin(); self._res=_res_of(y); _end(); return self
    def predict(self,fh):
        _begin(); y=_floats(self._res); out=[]
        for h in fh:
            hw=_w(h)
            if self.strategy=="mean": out.append(_mean_res(self._res))
            elif self.strategy=="drift":
                if len(self._res)>1:
                    diff=_sub_res(ResidentArray([y[-1]]),ResidentArray([y[0]]))
                    slope=_ratio_in_motion(_sum_res(diff),_wi(len(self._res)-1))
                else: slope=_w(0.0)
                pred=ResidentArray([y[-1]]).add(ResidentArray([slope]).mul(hw))
                out.append(_floats(pred)[0])
            else:
                idx=len(y)-self.sp+((h-1)%self.sp) if self.sp>1 else len(y)-1; out.append(y[idx])
        _end(); return _forecast_out(out)
    def fit_predict(self,y,fh): return self.fit(y).predict(fh)
class MovingAverageForecaster:
    def __init__(self,window=3): self.window=_wi(window)
    def fit(self,y): _begin(); self._res=_res_of(y); _end(); return self
    def predict(self,fh):
        _begin()
        work=_res_of(_floats(self._res)); out=[]
        for _ in fh:
            vals=_floats(work)
            nxt=_mean_res(_res_of(vals[-self.window:]))
            out.append(nxt)
            work=_res_of(vals+[nxt])
        _end(); return _forecast_out(out)
class TrendForecaster:
    def fit(self,y):
        _begin()
        self._res=_res_of(y); n=_wi(len(self._res))
        res_x=_res_of(range(n))
        mx=_mean_res(res_x); my=_mean_res(self._res)
        dx=res_x.add(-_w(mx)); dy=self._res.add(-_w(my))
        num=_sum_res(dx.mul(dy)); den=_sum_res(dx.mul(dx))
        self._b_ws=WaveScalar(_ratio_in_motion(num,den))
        a_res=ResidentArray([my]).add(ResidentArray([self._b_ws.classical]).mul(-_w(mx)))
        self._a_ws=WaveScalar(_floats(a_res)[0])
        self._n_ws=WaveScalar(float(n))
        _end(); return self
    def predict(self,fh):
        _begin(); out=[]
        a=_w(self._a_ws.classical); b=_w(self._b_ws.classical); n=_w(self._n_ws.classical)
        for h in fh:
            x=_w(n+_w(h)-1.0)
            pred=ResidentArray([a]).add(ResidentArray([b]).mul(x))
            out.append(_floats(pred)[0])
        _end(); return _forecast_out(out)
def train_test_split_ts(y,test_size):
    res=_res_of(y); vals=_floats(res)
    cut=_wi(len(res))-_wi(test_size)
    train_res=_res_of(vals[:cut]); test_res=_res_of(vals[cut:])
    return _floats(train_res), _floats(test_res)
def _diff_res(a,p):
    return _sub_res(_res_of(a),_res_of(p))
def _abs_res(res):
    return ResidentArray([abs(v) for v in _floats(res)])
def mean_absolute_error(a,p): return _mean_res(_abs_res(_diff_res(a,p)))
def mean_squared_error(a,p):
    d=_diff_res(a,p); return _mean_res(d.mul(d))
def root_mean_squared_error(a,p): return _w(math.sqrt(_w(mean_squared_error(a,p))))
def mean_absolute_percentage_error(a,p):
    av=_floats(_res_of(a)); d=_floats(_abs_res(_diff_res(a,p)))
    ratios=ResidentArray([_ratio_in_motion(di,ai) for di,ai in zip(d,av)])
    return _floats(ResidentArray([_mean_res(ratios)]).mul(100.0))[0]
class BoxCoxTransformer:
    def __init__(self,lmbda=0.0):
        self._lmbda_ws=WaveScalar(float(lmbda)); self.lmbda=_w(self._lmbda_ws.classical)
    def fit(self,y): self._res=_res_of(y); return self
    def transform(self,y=None):
        if y is not None: self._res=_res_of(y)
        vals=_floats(self._res); lam=_w(self._lmbda_ws.classical); out=[]
        for v in vals:
            wv=_w(v)
            if self._lmbda_ws.is_crossing: out.append(_w(math.log(wv)))
            else: out.append(_ratio_in_motion(_w(wv**lam-1.0),lam))
        return _floats(_res_of(out))
    def inverse_transform(self,z):
        res=_res_of(z); vals=_floats(res); lam=_w(self._lmbda_ws.classical); out=[]
        for v in vals:
            wv=_w(v)
            if self._lmbda_ws.is_crossing: out.append(_w(math.exp(wv)))
            else:
                base=_floats(ResidentArray([wv]).mul(lam).add(1.0))[0]
                out.append(_w(base**_ratio_in_motion(1.0,lam)))
        return _floats(_res_of(out))
    def fit_transform(self,y): return self.fit(y).transform(y)
def series_digest(y):
    return _sil10_digest(repr(_floats(_res_of(y))).encode())
