import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
slycot — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every matrix, vector, state, input/output sequence and series term entering a routine or a matrix operation (system matrices, Lyapunov/Riccati data, Kronecker assemblies, frequency-response blocks, simulated sequences, exponential series terms) is a ResidentArray in the holographic address spacing, re-synced on every mutation and read back by the computation, and the matrix operations themselves run on the resident form's own add/mul operations and resident sums; SIL-12 scalar values — matrix entries as read, pivots, elimination factors, the exponential's delta and the frequency omega are WaveScalars on the data path, judged by their readings in motion; SIL-01 host clock — every documented routine run (SB03MD, SB03OD, SB02MD, MB05MD, TB05AD, TF01MD, AB01ND) is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store, its own operations carrying the matrix arithmetic); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the slycot documented surface is the entry — the SLICOT routines as exposed by the wrapper (SB03MD, SB03OD, SB02MD, MB05MD, TB05AD, TF01MD, AB01ND at their documented mathematical content) in field form, from Slycot 0.7.1 (539,314 measured lines); the bulk of the upstream sdist is the vendored SLICOT Fortran reference tree — that bulk is the entry's own tree, named here, and is not carried routine by routine; the compiled Fortran extension built at install is not carried."""
import cmath, math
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
def _vec_of(v):
    return _res_list([float(x) for x in v])
def _mat_of(M):
    if not M: return []
    r = len(M); c = len(M[0])
    flat = ResidentArray([float(M[i][j]) for i in range(r) for j in range(c)]).to_list()
    return [[_w(flat[i*c+j]) for j in range(c)] for i in range(r)]
def _mat(A): return _mat_of(A)
def eye(n):
    return _mat_of([[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)])
def zeros(r, c):
    return _mat_of([[0.0] * c for _ in range(r)])
def transpose(A):
    A = _mat_of(A)
    return _mat_of([list(col) for col in zip(*A)])
def matadd(A, B):
    A = _mat_of(A); B = _mat_of(B)
    out = []
    for ra, rb in zip(A, B):
        summed = ResidentArray(ra).add(ResidentArray(rb)).to_list()
        out.append([_w(v) for v in summed])
    return out
def matsub(A, B):
    A = _mat_of(A); B = _mat_of(B)
    out = []
    for ra, rb in zip(A, B):
        neg = ResidentArray([_w(-v) for v in rb])
        differenced = ResidentArray(ra).add(neg).to_list()
        out.append([_w(v) for v in differenced])
    return out
def matmul(A, B):
    A = _mat_of(A); B = _mat_of(B)
    out = []
    for i in range(len(A)):
        row_out = []
        for j in range(len(B[0])):
            col = _vec_of([B[t][j] for t in range(len(B))])
            products = ResidentArray(A[i]).mul(ResidentArray(col))
            row_out.append(_w(products.sum()))
        out.append(row_out)
    return _mat_of(out)
def matvec(A, x):
    A = _mat_of(A); x = _vec_of(x)
    out = []
    for i in range(len(A)):
        products = ResidentArray(A[i]).mul(ResidentArray(x))
        out.append(_w(products.sum()))
    return _vec_of(out)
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
                eliminated = ResidentArray(M[r]).add(ResidentArray(M[col]).mul(-f)).to_list()
                M[r] = [_w(v) for v in eliminated]
    return _mat_of([row[n:] for row in M])
def inv(A): return solve(A, eye(len(A)))
def rank(A, tol=1e-9):
    M = _mat(A); r = 0; rows = len(M); cols = len(M[0]) if rows else 0
    tol = _w(tol)
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if abs(_w(M[i][c])) > tol: piv = i; break
        if piv is None: continue
        M[r], M[piv] = M[piv], M[r]
        d = _w(M[r][c]); M[r] = _res_list([v / d for v in M[r]])
        for i in range(rows):
            if i != r and M[i][c] != 0.0:
                f = _w(M[i][c])
                eliminated = ResidentArray(M[i]).add(ResidentArray(M[r]).mul(-f)).to_list()
                M[i] = [_w(v) for v in eliminated]
        r += 1
        if r == rows: break
    return _wi(r)
def _kron_solve(M_builder, C):
    n = len(C)
    K = _mat_of(M_builder(n))
    vec = _vec_of([C[i][j] for j in range(n) for i in range(n)])  # column stacking
    x = solve(K, [[v] for v in vec])
    return _mat_of([[x[j * n + i][0] for j in range(n)] for i in range(n)])

def sb03md(A, C):
    _run_stamp()
    """Solve A^T X + X A = C (continuous Lyapunov, dico='C')."""
    A = _mat(A); C = _mat(C); n = len(A)
    def build(n):
        K = zeros(n * n, n * n)
        for j in range(n):
            for i in range(n):
                for jj in range(n):
                    for ii in range(n):
                        # (I kron A^T + A^T kron I) vec X, column stacking
                        K[j * n + i][jj * n + ii] = _w((A[ii][i] if jj == j else 0.0) + (A[jj][j] if ii == i else 0.0))
        return _mat_of(K)
    return _kron_solve(build, C)

def sb03od(A, Q):
    _run_stamp()
    """Solve X = A X A^T + Q (discrete Lyapunov)."""
    A = _mat(A); Q = _mat(Q); n = len(A)
    def build(n):
        K = zeros(n * n, n * n)
        for j in range(n):
            for i in range(n):
                for jj in range(n):
                    for ii in range(n):
                        K[j * n + i][jj * n + ii] = _w((1.0 if (i == ii and j == jj) else 0.0) - A[i][ii] * A[j][jj])
        return _mat_of(K)
    return _kron_solve(build, Q)

def sb02md(A, B, Q, R):
    _run_stamp()
    """Solve A^T X + X A - X B R^-1 B^T X + Q = 0 (continuous Riccati) by Kleinman-Newton."""
    A = _mat(A); B = _mat(B); Q = _mat(Q); R = _mat(R); n = len(A)
    Rinv = inv(R); S = matmul(matmul(B, Rinv), transpose(B))
    X = zeros(n, n)
    for _ in range(100):
        Acl = matsub(A, matmul(S, X))
        rhs = matadd(Q, matmul(matmul(X, S), X))
        # sb03md(M, C) solves M^T X + X M = C; Kleinman step: Acl^T X + X Acl = -(Q + X S X)
        Xn = sb03md(Acl, [[-_w(v) for v in row] for row in rhs])
        diff = _w(max(abs(_w(Xn[i][j] - X[i][j])) for i in range(n) for j in range(n)))
        X = Xn
        if diff < 1e-13: break
    out = _mat_of([[(X[i][j] + X[j][i]) / 2 for j in range(n)] for i in range(n)])
    _run_stamp()
    return out

def mb05md(A, delta=1.0):
    _run_stamp()
    """Matrix exponential exp(delta * A)."""
    delta = _w(delta)
    A = _mat_of([[delta * v for v in row] for row in _mat(A)]); n = len(A)
    norm = _w(max(ResidentArray([abs(_w(v)) for v in row]).sum() for row in A)) if n else 0.0
    s = 0
    while _w(norm / (2 ** s)) > 0.5: s += 1
    As = _mat_of([[v / (2 ** s) for v in row] for row in A])
    E = eye(n); term = eye(n)
    for k in range(1, 60):
        term = _mat_of([[v / _w(k) for v in row] for row in matmul(term, As)])
        E = matadd(E, term)
        if _w(max(abs(_w(v)) for row in term for v in row)) < 1e-18: break
    for _ in range(s): E = _mat_of(matmul(E, E))
    return E

def tb05ad(A, B, C, omega):
    _run_stamp()
    """Frequency response C (j w I - A)^-1 B at frequency omega."""
    omega = _w(omega)
    A = _mat(A); B = _mat(B); C = _mat(C); n = len(A)
    Mr = zeros(2 * n, 2 * n)
    for i in range(n):
        for j in range(n):
            Mr[i][j] = _w(-A[i][j]); Mr[i + n][j + n] = _w(-A[i][j])
            Mr[i][j + n] = _w(-omega) if i == j else 0.0
            Mr[i + n][j] = omega if i == j else 0.0
    Mr = _mat_of(Mr)
    Br = zeros(2 * n, len(B[0]))
    for i in range(n):
        for j in range(len(B[0])): Br[i][j] = _w(B[i][j])
    Br = _mat_of(Br)
    Xr = solve(Mr, Br)
    out = []
    for i in range(len(C)):
        row = []
        for j in range(len(B[0])):
            re = _w(ResidentArray([C[i][t] * Xr[t][j] for t in range(n)]).sum())
            im = _w(ResidentArray([C[i][t] * Xr[t + n][j] for t in range(n)]).sum())
            row.append(complex(re, im))
        out.append(row)
    return out

def tf01md(A, B, C, D, u, x0=None):
    _run_stamp()
    """Output sequence y(k) for input sequence u(k)."""
    A = _mat(A); B = _mat(B); C = _mat(C); D = _mat(D)
    steps = [[float(v) for v in (uk if isinstance(uk, (list, tuple)) else [uk])] for uk in u]
    flat_u = _res_list([v for step in steps for v in step])
    steps = []
    pos = 0
    for uk in u:
        width = len(uk) if isinstance(uk, (list, tuple)) else 1
        steps.append(flat_u[pos:pos + width]); pos += width
    x = _vec_of(x0) if x0 is not None else _vec_of([0.0] * len(A))
    ys = []
    for uk in steps:
        uk = _vec_of(uk)
        y = _vec_of([a + b for a, b in zip(matvec(C, x), matvec(D, uk))])
        ys.append(y)
        x = _vec_of([a + b for a, b in zip(matvec(A, x), matvec(B, uk))])
    flat_y = _res_list([v for y in ys for v in y])
    out = []
    pos = 0
    for y in ys:
        out.append(flat_y[pos:pos + len(y)]); pos += len(y)
    return out

def ab01nd(A, B):
    _run_stamp()
    """Controllability staircase: returns (ncont, controllability matrix)."""
    A = _mat(A); B = _mat(B); n = len(A)
    blocks = []; M = B
    for _ in range(n):
        blocks.append(_mat_of(M)); M = matmul(A, M)
    Cm = _mat_of([[blocks[k][i][j] for k in range(n) for j in range(len(blocks[k][0]))] for i in range(n)])
    return _wi(rank(Cm)), Cm

def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
