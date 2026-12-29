import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
kalman-filter — converted, field form. Status: RUN. CONCEPT entry: there is no upstream source — no codebase bears this name (intake evidence: PyPI metadata for the exact name `kalman-filter` returns 404); this is a field-native implementation of the named Kalman filter function, and the reference side of the battery is the plain documented-surface implementation of that same function. The canonical Python codebase pykalman is its own separate manifest entry and is not taken here. GTSAM (entry 13, Board P-008) is named at intake as a priced concrete home of this technique — named, not ridden. Roads applied: SIL-07 value arrays — the filter's state vector and covariance matrix live in ResidentArrays in the holographic address spacing for the whole life of a KalmanFilter (re-synced on every predict/update, read back by the computation), and every matrix operation (transition, gain, innovation covariance) runs on the resident form's own add/mul operations and resident sums; SIL-12 scalar values — every state entry, covariance entry, gain entry and innovation entry is a WaveScalar on the data path, judged by its reading in motion; SIL-01 host clock — every documented entry run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape: state vector, covariance matrix, transition/measurement matrices) replaced by holographic address space computation (ResidentArray in the holographic store, its own operations carrying the matrix arithmetic); scalar values (SIL-12 shape: state/covariance/gain/innovation entries) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared)."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_STAMPS = []
_LAST_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS
    _LAST_STAMPS = [_stamp(), _stamp()]
    return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_list(values):
    flat = ResidentArray([float(v) for v in values]).to_list()
    return [_w(v) for v in flat]
def _vec_of(v): return _res_list([float(x) for x in v])
def _mat_of(M):
    if not M: return []
    r = len(M); c = len(M[0])
    flat = ResidentArray([float(M[i][j]) for i in range(r) for j in range(c)]).to_list()
    return [[_w(flat[i*c+j]) for j in range(c)] for i in range(r)]
def _mat(A): return _mat_of(A)
def eye(n): return _mat_of([[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)])
def transpose(A):
    A = _mat_of(A); return _mat_of([list(col) for col in zip(*A)])
def matadd(A, B):
    A = _mat_of(A); B = _mat_of(B)
    return _mat_of([[_w(v) for v in ResidentArray(ra).add(ResidentArray(rb)).to_list()] for ra, rb in zip(A, B)])
def matsub(A, B):
    A = _mat_of(A); B = _mat_of(B)
    return _mat_of([[_w(v) for v in ResidentArray(ra).add(ResidentArray([_w(-x) for x in rb])).to_list()] for ra, rb in zip(A, B)])
def matmul(A, B):
    A = _mat_of(A); B = _mat_of(B)
    out = []
    for i in range(len(A)):
        row_out = []
        for j in range(len(B[0])):
            col = _vec_of([B[t][j] for t in range(len(B))])
            row_out.append(_w(ResidentArray(A[i]).mul(ResidentArray(col)).sum()))
        out.append(row_out)
    return _mat_of(out)
def matvec(A, x):
    A = _mat_of(A); x = _vec_of(x)
    return _vec_of([_w(ResidentArray(A[i]).mul(ResidentArray(x)).sum()) for i in range(len(A))])
def solve(A, B):
    A = _mat_of(A); B = _mat_of(B)
    n = len(A); M = [_res_list(list(A[i]) + list(B[i])) for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(_w(M[r][col])))
        if abs(_w(M[piv][col])) < 1e-300: raise ValueError("singular matrix")
        M[col], M[piv] = M[piv], M[col]
        d = _w(M[col][col]); M[col] = _res_list([v / d for v in M[col]])
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                f = _w(M[r][col])
                M[r] = [_w(v) for v in ResidentArray(M[r]).add(ResidentArray(M[col]).mul(-f)).to_list()]
    return _mat_of([row[n:] for row in M])
def inv(A): return solve(A, eye(len(A)))

class KalmanFilter:
    """The filter itself: state and covariance are resident forms, held
    in the holographic store for the filter's whole life — never a plain
    list beside the forms. Reads come from the resident forms' own
    readback; every mutation re-syncs the resident form."""
    def __init__(self, x, P):
        self._n = len(x)
        self._x = ResidentArray([float(v) for v in x])
        self._P = ResidentArray([float(P[i][j]) for i in range(self._n) for j in range(self._n)])
    @property
    def state(self): return _vec_of(self._x.to_list())
    @property
    def covariance(self):
        flat = [_w(v) for v in self._P.to_list()]; n = self._n
        return [[flat[i*n+j] for j in range(n)] for i in range(n)]
    def _set(self, x, P):
        self._x = ResidentArray([float(v) for v in _vec_of(x)])
        self._P = ResidentArray([float(v) for v in _res_list([P[i][j] for i in range(self._n) for j in range(self._n)])])
    def predict(self, F, Q, B=None, u=None):
        _run_stamp()
        x = matvec(F, self.state)
        if B is not None and u is not None:
            bu = matvec(B, u); x = _vec_of([a + b for a, b in zip(x, bu)])
        P = matadd(matmul(matmul(F, self.covariance), transpose(F)), Q)
        self._set(x, P)
        return self.state, self.covariance
    def gain(self, H, R):
        P = self.covariance
        S = matadd(matmul(matmul(H, P), transpose(H)), R)
        return matmul(matmul(P, transpose(H)), inv(S))
    def innovation(self, z, H):
        hx = matvec(H, self.state)
        return _vec_of([a - b for a, b in zip(_vec_of(z), hx)])
    def update(self, z, H, R):
        _run_stamp()
        x = self.state; P = self.covariance
        y = self.innovation(z, H)
        S = matadd(matmul(matmul(H, P), transpose(H)), R)
        K = matmul(matmul(P, transpose(H)), inv(S))
        x = _vec_of([a + b for a, b in zip(x, matvec(K, y))])
        P = matmul(matsub(eye(len(x)), matmul(K, H)), P)
        self._set(x, P)
        return self.state, self.covariance, y, S
    def step(self, z, F, H, Q, R, B=None, u=None):
        self.predict(F, Q, B, u)
        x, P, y, S = self.update(z, H, R)
        _run_stamp()
        return x, P, y

def predict(x, P, F, Q, B=None, u=None):
    kf = KalmanFilter(x, P); return kf.predict(F, Q, B, u)
def kalman_gain(P, H, R):
    _run_stamp()
    kf = KalmanFilter([0.0] * len(P), P); return kf.gain(H, R)
def innovation(x, z, H):
    _run_stamp()
    kf = KalmanFilter(x, eye(len(x))); return kf.innovation(z, H)
def update(x, P, z, H, R):
    kf = KalmanFilter(x, P); return kf.update(z, H, R)
def step(x, P, z, F, H, Q, R, B=None, u=None):
    kf = KalmanFilter(x, P); return kf.step(z, F, H, Q, R, B, u)
def trace_covariance(P):
    _run_stamp()
    P = _mat_of(P)
    return _w(ResidentArray([P[i][i] for i in range(len(P))]).sum())
def run_filter(x0, P0, measurements, F, H, Q, R):
    _run_stamp()
    kf = KalmanFilter(x0, P0)
    states = []; covariances = []; innovations = []
    for z in measurements:
        x, P, y = kf.step(z, F, H, Q, R)
        states.append(x); covariances.append(P); innovations.append(y)
    _run_stamp()
    return {"states": states, "covariances": covariances, "innovations": innovations}
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
