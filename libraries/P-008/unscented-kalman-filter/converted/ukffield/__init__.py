"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
unscented-kalman-filter — converted, field form. Status: RUN. CONCEPT-BUILT at its label. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Residence: an UnscentedKalmanFilter holds its state mean, covariance, sigma points and weights in kept ResidentArrays in the holographic store for the filter's whole life — re-seated/re-synced on every mutation, read back by the predict/update computation; no plain-list state is held beside the forms. Replaced shapes named in RECORD.md."""
import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))

import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(round(WaveScalar(float(x)).classical))
def _res_list(values):
    flat=ResidentArray([float(v) for v in values]).to_list()
    return [_w(v) for v in flat]
def _vec_of(v): return _res_list([float(x) for x in v])
def _mat_of(M):
    if not M: return []
    r=len(M); c=len(M[0])
    flat=ResidentArray([float(M[i][j]) for i in range(r) for j in range(c)]).to_list()
    return [[_w(flat[i*c+j]) for j in range(c)] for i in range(r)]
def _res(values): return _vec_of(values)
def _ires(values):
    flat=ResidentArray([float(v) for v in values]).to_list()
    return [_wi(v) for v in flat]
def _vec(v): return _vec_of(v)
def _mat(M): return _mat_of(M)
def _dot(a,b):
    ra=ResidentArray([float(x) for x in a]); rb=ResidentArray([float(y) for y in b])
    return _w(ra.mul(rb).sum())
def _sum(values): return _w(ResidentArray([float(v) for v in values]).sum())
def _matvec(M,v):
    return [_dot(row,v) for row in M]
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def _chol(M):
    M=_mat(M); n=len(M); L=[[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            s=_dot(L[i][:j],L[j][:j]) if j else 0.0
            L[i][j]=_w(math.sqrt(max(_w(M[i][i]-s),0.0))) if i==j else _w((M[i][j]-s)/L[j][j])
            L[i]=_vec(L[i])
    return L
def _matT(M): return [[M[j][i] for j in range(len(M))] for i in range(len(M[0]))]
def _matmul(A,B):
    Bt=_matT(B); return [[_dot(row,col) for col in Bt] for row in A]
def _solve(A,b):
    A=_mat(A); b=_vec(b); n=len(A); M=[list(A[i])+[b[i]] for i in range(n)]
    for c in range(n):
        p=c
        best=abs(_w(M[c][c]))
        for r in range(c+1,n):
            v=abs(_w(M[r][c]))
            if v>best: best=v; p=r
        M[c],M[p]=M[p],M[c]
        for r in range(n):
            if r!=c:
                f=_w(M[r][c]/M[c][c])
                for k in range(c,n+1): M[r][k]=_w(M[r][k]-f*M[c][k])
                M[r]=_vec(M[r])
    return _vec([M[i][n]/M[i][i] for i in range(n)])
def _weights_calc(n,alpha=1.0,beta=2.0,kappa=0.0):
    n=_wi(n); alpha=_w(alpha); beta=_w(beta); kappa=_w(kappa)
    lam=_w(alpha*alpha*(n+kappa)-n); wm=[_w(lam/(n+lam))]; wc=[_w(lam/(n+lam)+(1-alpha*alpha+beta))]
    for i in range(2*n): wm.append(_w(1.0/(2*(n+lam)))); wc.append(_w(1.0/(2*(n+lam))))
    return _vec(wm),_vec(wc),_w(lam)
def _sigma_calc(mean,cov,alpha=1.0,beta=2.0,kappa=0.0):
    mean=_vec(mean); cov=_mat(cov); n=len(mean)
    wm,wc,lam=_weights_calc(n,alpha,beta,kappa)
    scaled=_mat([[cov[i][j]*(n+lam) for j in range(n)] for i in range(n)])
    L=_chol(scaled); pts=[_vec(mean)]
    for j in range(n): pts.append(_vec([mean[i]+L[i][j] for i in range(n)]))
    for j in range(n): pts.append(_vec([mean[i]-L[i][j] for i in range(n)]))
    return pts,wm,wc
def _transform_calc(pts,wm,wc,noise=None):
    pts=[_vec(p) for p in pts]; wm=_vec(wm); wc=_vec(wc); n=len(pts[0])
    mean=_vec([_dot(wm,[pts[k][i] for k in range(len(pts))]) for i in range(n)])
    cov=[[0.0]*n for _ in range(n)]
    for k in range(len(pts)):
        d=_vec([pts[k][i]-mean[i] for i in range(n)])
        for i in range(n):
            for j in range(n): cov[i][j]=_w(cov[i][j]+wc[k]*d[i]*d[j])
    cov=_mat(cov)
    if noise:
        noise=_mat(noise)
        cov=_mat([[cov[i][j]+noise[i][j] for j in range(n)] for i in range(n)])
    return mean,cov

class UnscentedKalmanFilter:
    """The filter itself: state mean, covariance, sigma points and
    weights are resident forms, held in kept ResidentArrays in the
    holographic store for the filter's whole life — never a plain list
    state held beside the forms. Reads come from the resident forms'
    own readback (to_list() through WaveScalar); every mutation
    re-seats/re-syncs the resident forms (_set / _seat_sigma)."""
    def __init__(self,mean,cov,alpha=1.0,beta=2.0,kappa=0.0):
        self._n=len(mean)
        self._params=ResidentArray([float(alpha),float(beta),float(kappa)])
        self._mean=ResidentArray([float(v) for v in mean])
        self._cov=ResidentArray([float(cov[i][j]) for i in range(self._n) for j in range(self._n)])
        self._sigma=None; self._wm=None; self._wc=None; self._lam=None; self._sigma_count=0
    @property
    def _alpha_beta_kappa(self): return [_w(v) for v in self._params.to_list()]
    @property
    def mean(self): return _vec_of(self._mean.to_list())
    state=mean
    @property
    def covariance(self):
        flat=[_w(v) for v in self._cov.to_list()]; n=self._n
        return [[flat[i*n+j] for j in range(n)] for i in range(n)]
    @property
    def sigma(self):
        if self._sigma is None: return []
        flat=[_w(v) for v in self._sigma.to_list()]; n=self._n
        return [[flat[k*n+j] for j in range(n)] for k in range(self._sigma_count)]
    @property
    def weights_m(self): return [] if self._wm is None else _vec_of(self._wm.to_list())
    @property
    def weights_c(self): return [] if self._wc is None else _vec_of(self._wc.to_list())
    @property
    def lam(self): return None if self._lam is None else _w(self._lam.classical)
    def _set(self,mean,cov):
        self._mean=ResidentArray([float(v) for v in _vec_of(mean)])
        self._cov=ResidentArray([float(v) for v in _res_list([cov[i][j] for i in range(self._n) for j in range(self._n)])])
    def _seat_sigma(self,pts,wm,wc,lam):
        self._sigma_count=len(pts)
        self._sigma=ResidentArray([float(v) for p in pts for v in _vec_of(p)])
        self._wm=ResidentArray([float(v) for v in _vec_of(wm)])
        self._wc=ResidentArray([float(v) for v in _vec_of(wc)])
        self._lam=WaveScalar(float(lam))
    def sigma_points(self):
        _run_stamp()
        alpha,beta,kappa=self._alpha_beta_kappa
        pts,wm,wc=_sigma_calc(self.mean,self.covariance,alpha,beta,kappa)
        _,_,lam=_weights_calc(self._n,alpha,beta,kappa)
        self._seat_sigma(pts,wm,wc,lam)
        return self.sigma,self.weights_m,self.weights_c
    def predict(self,fx,process_noise):
        _run_stamp()
        pts,wm,wc=self.sigma_points()
        prop=[_vec(fx(p)) for p in self.sigma]
        mean,cov=_transform_calc(prop,self.weights_m,self.weights_c,process_noise)
        self._set(mean,cov)
        return self.mean,self.covariance
    def update(self,z,hx,meas_noise):
        _run_stamp()
        mean=self.mean; cov=self.covariance; z=_vec(z)
        pts,wm,wc=self.sigma_points()
        zpts=[_vec(hx(p)) for p in self.sigma]
        zmean,zcov=_transform_calc(zpts,self.weights_m,self.weights_c,meas_noise)
        m=len(z); n=len(mean); cross=[[0.0]*m for _ in range(n)]
        held=self.sigma; held_wc=self.weights_c
        for k in range(len(held)):
            dx=_vec([held[k][i]-mean[i] for i in range(n)]); dz=_vec([zpts[k][j]-zmean[j] for j in range(m)])
            for i in range(n):
                for j in range(m): cross[i][j]=_w(cross[i][j]+held_wc[k]*dx[i]*dz[j])
        cross=_mat(cross)
        K=[list(_solve(_matT(zcov),cross[i])) for i in range(n)]
        innov=_vec([z[j]-zmean[j] for j in range(m)])
        newmean=_vec([mean[i]+_dot(K[i],innov) for i in range(n)])
        KZK=_matmul(_matmul(K,zcov),_matT(K))
        newcov=_mat([[cov[i][j]-KZK[i][j] for j in range(n)] for i in range(n)])
        self._set(newmean,newcov)
        return self.mean,self.covariance
    def filter_step(self,fx,hx,z,process_noise,meas_noise):
        _run_stamp()
        self.predict(fx,process_noise)
        return self.update(z,hx,meas_noise)

def weights(n,alpha=1.0,beta=2.0,kappa=0.0):
    _run_stamp(); return _weights_calc(n,alpha,beta,kappa)
def sigma_points(mean,cov,alpha=1.0,beta=2.0,kappa=0.0):
    _run_stamp()
    ukf=UnscentedKalmanFilter(mean,cov,alpha,beta,kappa)
    pts,wm,wc=ukf.sigma_points()
    return pts,wm,wc
def unscented_transform(pts,wm,wc,noise=None):
    _run_stamp(); return _transform_calc(pts,wm,wc,noise)
def predict(mean,cov,fx,process_noise,alpha=1.0,beta=2.0,kappa=0.0):
    _run_stamp()
    ukf=UnscentedKalmanFilter(mean,cov,alpha,beta,kappa)
    return ukf.predict(fx,process_noise)
def update(mean,cov,z,hx,meas_noise,alpha=1.0,beta=2.0,kappa=0.0):
    _run_stamp()
    ukf=UnscentedKalmanFilter(mean,cov,alpha,beta,kappa)
    return ukf.update(z,hx,meas_noise)
def filter_step(mean,cov,fx,hx,z,process_noise,meas_noise):
    _run_stamp()
    ukf=UnscentedKalmanFilter(mean,cov)
    return ukf.filter_step(fx,hx,z,process_noise,meas_noise)
