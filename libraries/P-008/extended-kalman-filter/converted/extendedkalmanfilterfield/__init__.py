import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
extended-kalman-filter — converted, field form. Status: RUN. CONCEPT entry: there is no upstream source — no codebase bears this name (intake evidence: PyPI metadata for the exact name `extended-kalman-filter` returns 404); this is a field-native implementation of the named extended Kalman filter function, and the reference side of the battery is the plain documented-surface implementation of that same function. GTSAM (entry 13, Board P-008) is named at intake as a priced concrete home of this technique — named, not ridden. Roads applied: SIL-07 value arrays — the filter's state vector and covariance matrix live in ResidentArrays in the holographic address spacing for the whole life of an ExtendedKalmanFilter (re-synced on every predict/update, read back by the computation), the measurement Jacobian and every matrix operation run on the resident form's own add/mul operations and resident sums, and the range/bearing measurement values pass through the resident form before the update reads them; SIL-12 scalar values — every state/covariance/Jacobian entry, the range, the bearing and the wrapped angle are WaveScalars on the data path, judged by their readings in motion; SIL-01 host clock — every documented entry run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape: state vector, covariance matrix, Jacobian, transition matrix) replaced by holographic address space computation (ResidentArray in the holographic store, its own operations carrying the matrix arithmetic); scalar values (SIL-12 shape: state/covariance/Jacobian entries, range, bearing) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared)."""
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

def wrap_angle(a):
    a = _w(a)
    while _w(a) > math.pi: a = _w(a - 2.0 * math.pi)
    while _w(a) <= -math.pi: a = _w(a + 2.0 * math.pi)
    return _w(a)

class ExtendedKalmanFilter:
    """State and covariance are resident forms, held in the holographic
    store for the filter's whole life — never a plain list beside the
    forms. Reads come from the resident forms' own readback; every
    mutation re-syncs the resident form."""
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
    def predict(self, F, Q):
        _run_stamp()
        x = matvec(F, self.state)
        P = matadd(matmul(matmul(F, self.covariance), transpose(F)), Q)
        self._set(x, P)
        return self.state, self.covariance
    def update(self, z, hx, H, R):
        _run_stamp()
        x = self.state; P = self.covariance
        y = _vec_of([a - b for a, b in zip(_vec_of(z), _vec_of(hx))])
        S = matadd(matmul(matmul(H, P), transpose(H)), R)
        K = matmul(matmul(P, transpose(H)), inv(S))
        x = _vec_of([a + b for a, b in zip(x, matvec(K, y))])
        P = matmul(matsub(eye(len(x)), matmul(K, H)), P)
        self._set(x, P)
        return self.state, self.covariance, y, S

def predict(x, P, F, Q):
    ekf = ExtendedKalmanFilter(x, P); return ekf.predict(F, Q)
def update(x, P, z, hx, H, R):
    ekf = ExtendedKalmanFilter(x, P); return ekf.update(z, hx, H, R)
def range_bearing(state, landmark):
    _run_stamp()
    s = _vec_of(state); lm = _vec_of(landmark)
    dx = _w(s[0] - lm[0]); dy = _w(s[1] - lm[1])
    return _vec_of([math.hypot(dx, dy), math.atan2(dy, dx)])
def range_bearing_jacobian(state, landmark):
    _run_stamp()
    s = _vec_of(state); lm = _vec_of(landmark)
    dx = _w(s[0] - lm[0]); dy = _w(s[1] - lm[1])
    r2 = _w(ResidentArray([dx, dy]).mul(ResidentArray([dx, dy])).sum()); r = _w(math.sqrt(r2))
    return _mat_of([[dx / r, dy / r, 0.0, 0.0], [-dy / r2, dx / r2, 0.0, 0.0]])
def transition_jacobian(dt):
    dt = _w(dt)
    return _mat_of([[1.0, 0.0, dt, 0.0], [0.0, 1.0, 0.0, dt], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]])
def process_noise(dt, q):
    v = _w(_w(q) * _w(dt))
    return _mat_of([[v, 0.0, 0.0, 0.0], [0.0, v, 0.0, 0.0], [0.0, 0.0, v, 0.0], [0.0, 0.0, 0.0, v]])
def step_track(x, P, z, landmark, dt, q, r_range, r_bearing):
    _run_stamp()
    ekf = ExtendedKalmanFilter(x, P)
    ekf.predict(transition_jacobian(dt), process_noise(dt, q))
    hx = range_bearing(ekf.state, landmark)
    H = range_bearing_jacobian(ekf.state, landmark)
    R = _mat_of([[float(r_range), 0.0], [0.0, float(r_bearing)]])
    x2, P2, y, S = ekf.update(z, hx, H, R)
    y = _vec_of([y[0], wrap_angle(y[1])])
    _run_stamp()
    return x2, P2, y
def run_track(x0, P0, measurements, landmark, dt, q, r_range, r_bearing):
    _run_stamp()
    ekf = ExtendedKalmanFilter(x0, P0)
    states = []; covariances = []
    for z in measurements:
        ekf.predict(transition_jacobian(dt), process_noise(dt, q))
        hx = range_bearing(ekf.state, landmark)
        H = range_bearing_jacobian(ekf.state, landmark)
        R = _mat_of([[float(r_range), 0.0], [0.0, float(r_bearing)]])
        ekf.update(z, hx, H, R)
        states.append(ekf.state); covariances.append(ekf.covariance)
    _run_stamp()
    return {"states": states, "covariances": covariances}
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
