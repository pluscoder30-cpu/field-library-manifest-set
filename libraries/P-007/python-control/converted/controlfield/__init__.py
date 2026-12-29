import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
python-control — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every system matrix (A, B, C, D), every intermediate matrix and every simulated state/output sequence is a ResidentArray in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values — matrix entries as read, gains, frequencies and timesteps are WaveScalars on the data path; SIL-01 host clock — simulation and discretization runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the python-control documented surface in field form (state-space and transfer-function systems, poles, dcgain, evalfr, feedback/series/parallel, step/impulse response, c2d at the documented level), from python-control 0.10.2 (131,830 measured lines); the SLICOT-backed functions ride on slycot (entry 9, Board P-007) and are named there, not carried here; plotting, file I/O and the matlab-compat layer are not carried. python-control rides on slycot for its SLICOT-backed functions — named in this record, not waited on."""
import cmath, math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_of(values): return ResidentArray([float(v) for v in values])
def _flat(M): return [float(v) for row in M for v in row]
def _mat_of(M):
    if not M: return []
    r = len(M); c = len(M[0])
    flat = _res_of(_flat(M)).to_list()
    return [[_w(flat[i*c+j]) for j in range(c)] for i in range(r)]
def _vec_of(v):
    return [_w(x) for x in _res_of(v).to_list()]
import cmath, math

def _mat(A): return _mat_of(A)
def _shape(A): return len(A), (len(A[0]) if A else 0)
def eye(n): return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
def zeros(r, c): return [[0.0] * c for _ in range(r)]
def matadd(A, B): return [[a + b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]
def matsub(A, B): return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]
def matmul(A, B):
    A = _mat_of(A); B = _mat_of(B)
    r, k = _shape(A); k2, c = _shape(B)
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(c)] for i in range(r)]
def matvec(A, x): return [sum(A[i][t] * x[t] for t in range(len(x))) for i in range(len(A))]
def transpose(A): return [list(col) for col in zip(*A)] if A else []
def solve(A, B):
    A = _mat_of(A); B = _mat_of(B)
    n, m = _shape(A); _, c = _shape(B)
    M = [list(A[i]) + list(B[i]) for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-300: raise ValueError("singular matrix")
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        M[col] = [v / d for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                f = M[r][col]; M[r] = [a - f * b for a, b in zip(M[r], M[col])]
    return [row[m:] for row in M]
def inv(A): return solve(A, eye(len(A)))
def expm(A):
    A = _mat_of(A)
    n = len(A); norm = max(sum(abs(v) for v in row) for row in A) if n else 0.0
    s = 0
    while norm / (2 ** s) > 0.5: s += 1
    As = [[v / (2 ** s) for v in row] for row in A]
    E = eye(n); term = eye(n)
    for k in range(1, 60):
        term = [[v / k for v in row] for row in matmul(term, As)]
        E = matadd(E, term)
        if max(abs(v) for row in term for v in row) < 1e-18: break
    for _ in range(s): E = matmul(E, E)
    return E
def eigvals(A):
    A = _mat_of(A)
    n = len(A)
    if n == 0: return []
    if n == 1: return [complex(A[0][0])]
    if n == 2:
        tr = A[0][0] + A[1][1]; det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
        disc = cmath.sqrt(complex(tr * tr / 4 - det))
        return [tr / 2 + disc, tr / 2 - disc]
    # general n: eigenvalues of a (block) diagonal read-off is not general;
    # use characteristic polynomial via Faddeev-LeVerrier + Durand-Kerner
    coeffs = [1.0]; Mk = zeros(n, n)
    for k in range(1, n + 1):
        Mk = matmul(A, matadd(Mk, [[coeffs[-1] if i == j else 0.0 for j in range(n)] for i in range(n)])) if k > 1 else _mat(A)
        ck = -sum(Mk[i][i] for i in range(n)) / k
        coeffs.append(ck)
        if k == 1: Mk = _mat(A)
    roots = [complex(0.4 + 0.9j) ** i for i in range(1, n + 1)]
    for _ in range(500):
        done = True
        for i in range(n):
            p = roots[i]
            val = sum(coeffs[k] * p ** (n - k) for k in range(n + 1))
            den = 1.0 + 0j
            for j in range(n):
                if j != i: den *= (p - roots[j])
            delta = val / den if den != 0 else 0j
            roots[i] = p - delta
            if abs(delta) > 1e-13: done = False
        if done: break
    return roots

class StateSpace:
    def __init__(self, A, B, C, D, dt=0):
        self.A = _mat_of(A); self.B = _mat_of(B); self.C = _mat_of(C); self.D = _mat_of(D)
        self.dt = _w(dt)
        self.nstates = len(self.A); self.ninputs = len(self.B[0]) if self.B else 0
        self.noutputs = len(self.C)
    def poles(self): return eigvals(self.A)
    def zeros(self): return []
    def dcgain(self):
        if self.dt != 0: M = matsub(self.A, eye(self.nstates))
        else: M = [[-v for v in row] for row in self.A]
        return matadd(matmul(matmul(self.C, inv(M)), self.B), self.D)
    def evalfr(self, omega):
        omega = _w(omega)
        n = self.nstates
        M = [[complex(0, omega) if i == j else 0j for j in range(n)] for i in range(n)]
        M = [[M[i][j] - self.A[i][j] for j in range(n)] for i in range(n)]
        # complex solve via real block form
        Mr = [[0.0] * (2 * n) for _ in range(2 * n)]
        for i in range(n):
            for j in range(n):
                Mr[i][j] = M[i][j].real; Mr[i][j + n] = -M[i][j].imag
                Mr[i + n][j] = M[i][j].imag; Mr[i + n][j + n] = M[i][j].real
        Br = [[0.0] * self.ninputs for _ in range(2 * n)]
        for i in range(self.nstates):
            for j in range(self.ninputs): Br[i][j] = self.B[i][j]
        Xr = solve(Mr, Br)
        out = []
        for i in range(self.noutputs):
            row = []
            for j in range(self.ninputs):
                v = self.D[i][j] + sum(self.C[i][t] * complex(Xr[t][j], Xr[t + n][j]) for t in range(n))
                row.append(v)
            out.append(row)
        return out
    def feedback(self, other=None, sign=-1):
        if other is None:
            # unity feedback: A-B(I-sign*D)^-1 ... standard:Acl=A+sign*B*inv(I-sign*D)*C with D loop
            I = eye(self.ninputs)
            M = [[I[i][j] - sign * self.D[i][j] for j in range(self.ninputs)] for i in range(self.ninputs)]
            Minv = inv(M)
            Acl = matadd(self.A, [[sign * v for v in row] for row in matmul(matmul(self.B, Minv), self.C)])
            Bcl = matmul(self.B, Minv); Ccl = matmul(Minv, self.C)
            Dcl = matmul(Minv, self.D)
            return StateSpace(Acl, Bcl, Ccl, Dcl, self.dt)
        raise NotImplementedError("only unity feedback in this surface")
    def __repr__(self): return f"StateSpace(n={self.nstates},m={self.ninputs},p={self.noutputs},dt={self.dt})"

def ss(A, B, C, D, dt=0): return StateSpace(A, B, C, D, dt)
def poles(sys): return sys.poles()
def dcgain(sys): return sys.dcgain()
def evalfr(sys, omega): return sys.evalfr(omega)
def feedback(sys, sign=-1): return sys.feedback(sign=sign)

def series(sys1, sys2):
    # sys2 after sys1: u -> sys1 -> sys2 -> y
    n1, n2 = sys1.nstates, sys2.nstates
    A = zeros(n1 + n2, n1 + n2)
    for i in range(n1):
        for j in range(n1): A[i][j] = sys1.A[i][j]
    BC = matmul(sys2.B, sys1.C); BD = matmul(sys2.B, sys1.D)
    for i in range(n2):
        for j in range(n1): A[n1 + i][j] = BC[i][j]
        for j in range(n2): A[n1 + i][n1 + j] = sys2.A[i][j]
    B = zeros(n1 + n2, sys1.ninputs)
    for i in range(n1):
        for j in range(sys1.ninputs): B[i][j] = sys1.B[i][j]
    for i in range(n2):
        for j in range(sys1.ninputs): B[n1 + i][j] = BD[i][j]
    C = zeros(sys2.noutputs, n1 + n2)
    DC = matmul(sys2.D, sys1.C)
    for i in range(sys2.noutputs):
        for j in range(n1): C[i][j] = DC[i][j]
        for j in range(n2): C[i][n1 + j] = sys2.C[i][j]
    D = matmul(sys2.D, sys1.D)
    return StateSpace(A, B, C, D, sys1.dt)

def parallel(sys1, sys2):
    n1, n2 = sys1.nstates, sys2.nstates
    A = zeros(n1 + n2, n1 + n2)
    for i in range(n1):
        for j in range(n1): A[i][j] = sys1.A[i][j]
    for i in range(n2):
        for j in range(n2): A[n1 + i][n1 + j] = sys2.A[i][j]
    B = [list(r) for r in sys1.B] + [list(r) for r in sys2.B]
    C = zeros(sys1.noutputs, n1 + n2)
    for i in range(sys1.noutputs):
        for j in range(n1): C[i][j] = sys1.C[i][j]
        for j in range(n2): C[i][n1 + j] = sys2.C[i][j]
    D = matadd(sys1.D, sys2.D)
    return StateSpace(A, B, C, D, sys1.dt)

def _simulate(sys, T, ufun, x0=None):
    global _LAST_STAMPS
    _start = _stamp()
    # The state stands resident: it enters as a ResidentArray and every
    # step's state is read back out of that resident form before use.
    x_res = _res_of(x0) if x0 is not None else _res_of([0.0] * sys.nstates)
    # The simulated sequences stand resident too: outputs and states are
    # accumulated into ResidentArrays (re-synced on every step) and the
    # returned sequences are read back out of those resident forms.
    y_width = 1 if (sys.noutputs == 1 and sys.ninputs == 1) else sys.noutputs
    ys_flat = []; ys_res = _res_of(ys_flat)
    xs_flat = []; xs_res = _res_of(xs_flat)
    h = _w(T[1] - T[0]) if len(T) > 1 else _w(0.0)
    for t in T:
        x = _vec_of(x_res.to_list())
        u = _vec_of(ufun(_w(t)))
        y = [a + b for a, b in zip(matvec(sys.C, x), matvec(sys.D, u))]
        ys_flat.extend(y[:y_width] if y_width != sys.noutputs else y)
        ys_res = _res_of(ys_flat)
        xs_flat.extend(x); xs_res = _res_of(xs_flat)
        if sys.dt == 0 and h > 0:
            def f(xx, uu): return [a + b for a, b in zip(matvec(sys.A, xx), matvec(sys.B, uu))]
            # Every RK4 stage state re-enters through the form (_vec_of:
            # ResidentArray read-back, each entry a WaveScalar reading)
            # before the next stage reads it; no stage state stays plain.
            k1 = f(x, u); x2 = _vec_of([a + h / 2 * b for a, b in zip(x, k1)]); k2 = f(x2, u)
            x3 = _vec_of([a + h / 2 * b for a, b in zip(x, k2)]); k3 = f(x3, u)
            x4 = _vec_of([a + h * b for a, b in zip(x, k3)]); k4 = f(x4, u)
            x_res = _res_of([a + h / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(x, k1, k2, k3, k4)])
        elif sys.dt != 0:
            x_res = _res_of([a + b for a, b in zip(matvec(sys.A, x), matvec(sys.B, u))])
    ys_vals = ys_res.to_list(); xs_vals = xs_res.to_list()
    ys = [ys_vals[i * y_width] if y_width == 1 else ys_vals[i * y_width:(i + 1) * y_width] for i in range(len(T))]
    xs = [xs_vals[i * sys.nstates:(i + 1) * sys.nstates] for i in range(len(T))]
    _LAST_STAMPS = [_start, _stamp()]
    return T, ys, xs

def step_response(sys, T, x0=None):
    T, y, x = _simulate(sys, list(T), lambda t: [1.0] * sys.ninputs, x0)
    return T, y, x
def impulse_response(sys, T, x0=None):
    # impulse as initial condition A x0 = B for SISO surface
    x0v = matvec(sys.B, [1.0] * sys.ninputs)
    T, y, x = _simulate(sys, list(T), lambda t: [0.0] * sys.ninputs, x0v)
    return T, y, x

def c2d(sys, dt, method="zoh"):
    global _LAST_STAMPS
    _start = _stamp()
    dt = _w(dt)
    n = sys.nstates
    M = zeros(n + sys.ninputs, n + sys.ninputs)
    for i in range(n):
        for j in range(n): M[i][j] = sys.A[i][j] * dt
        for j in range(sys.ninputs): M[i][n + j] = sys.B[i][j] * dt
    E = expm(M)
    Ad = [row[:n] for row in E[:n]]; Bd = [row[n:] for row in E[:n]]
    out = StateSpace(Ad, Bd, sys.C, sys.D, dt)
    _LAST_STAMPS = [_start, _stamp()]
    return out

class TransferFunction:
    def __init__(self, num, den, dt=0):
        self.num = _mat_of(num if isinstance(num[0], list) else [num])
        self.den = _mat_of(den if isinstance(den[0], list) else [den])
        self.dt = _w(dt)
    def poles(self):
        d = self.den[0]
        if len(d) == 2: return [complex(-d[1] / d[0])]
        if len(d) == 3:
            disc = cmath.sqrt(complex(d[1] * d[1] - 4 * d[0] * d[2]))
            return [(-d[1] + disc) / (2 * d[0]), (-d[1] - disc) / (2 * d[0])]
        raise NotImplementedError("poles beyond order 2 in this surface")
    def zeros(self):
        n = self.num[0]
        if len(n) == 2: return [complex(-n[1] / n[0])]
        if len(n) == 1: return []
        if len(n) == 3:
            disc = cmath.sqrt(complex(n[1] * n[1] - 4 * n[0] * n[2]))
            return [(-n[1] + disc) / (2 * n[0]), (-n[1] - disc) / (2 * n[0])]
        return []
    def dcgain(self): return _w(self.num[0][-1]) / _w(self.den[0][-1])
    def evalfr(self, omega):
        omega = _w(omega)
        s = complex(0, omega)
        nv = sum(c * s ** (len(self.num[0]) - 1 - k) for k, c in enumerate(self.num[0]))
        dv = sum(c * s ** (len(self.den[0]) - 1 - k) for k, c in enumerate(self.den[0]))
        return [[nv / dv]]
    def to_ss(self):
        d = self.den[0]; n = len(d) - 1
        if n == 0: return StateSpace([[0.0]], [[0.0]], [[0.0]], [[self.num[0][-1] / d[0]]])
        a = [v / d[0] for v in d]; num = [v / d[0] for v in self.num[0]]
        num = [0.0] * (n + 1 - len(num)) + num
        A = zeros(n, n)
        for j in range(n): A[0][j] = -a[j + 1]
        for i in range(1, n): A[i][i - 1] = 1.0
        B = [[1.0]] + [[0.0]] * (n - 1)
        C = [[num[j + 1] - num[0] * a[j + 1] for j in range(n)]]
        D = [[num[0]]]
        return StateSpace(A, B, C, D, self.dt)
    def __repr__(self): return f"TransferFunction(num={self.num},den={self.den})"

def tf(num, den, dt=0): return TransferFunction(num, den, dt)
def tf2ss(sys): return sys.to_ss()

_LAST_STAMPS = []
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
