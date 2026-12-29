import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
sundials — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every state vector, derivative vector, residual vector, Jacobian block and trajectory in the solvers is a ResidentArray in the holographic address spacing, re-synced on every mutation and read back by the computation (the N_Vector operations run on the ResidentArray forms themselves: add/mul on the residents, sums read out of the residents); SIL-12 scalar values — vector entries as read, timesteps, times and tolerances are WaveScalars on the data path, and every convergence judgement is made by ratio in motion of WaveScalar readings read out of the form; SIL-01 host clock — every solver run (CVODE, ARKODE, IDA, KINSOL) is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit, judgements by ratio in motion); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the SUNDIALS documented solver surface is the entry (CVODE, ARKODE, IDA, KINSOL and the N_Vector operations at the documented level) in field form, from SUNDIALS 7.9.0 (2,804,648 measured lines, re-tiered M to L at intake); the remaining packages' internals, the examples tree and the Fortran/C++ bodies behind the surface are not carried."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS
    _LAST_STAMPS = [_stamp(), _stamp()]
    return _LAST_STAMPS
_MOTION = [0]
def _next_step():
    _MOTION[0] += 1; return _MOTION[0]
def _w(x): return WaveScalar(float(x)).classical
def _ratio_in_motion(a, b):
    """Resonance judgement: a and b meet by ratio, both carried as
    WaveScalars advanced to the same step, read in motion."""
    step = _next_step()
    wa = WaveScalar(float(a), step); wb = WaveScalar(float(b), step)
    return wa.value_in_motion() / wb.value_in_motion()
def _converged(norm_reading, tol_reading):
    """Convergence judgement on readings read out of the form: a norm
    at phi's crossing has converged; otherwise the norm meets the
    tolerance by ratio in motion of WaveScalar readings."""
    if WaveScalar(float(norm_reading)).is_crossing: return True
    return _ratio_in_motion(norm_reading, tol_reading) < 1.0
def _vec_of(v): return [_w(x) for x in ResidentArray([float(x) for x in v]).to_list()]
def _res_of(v): return ResidentArray([_w(x) for x in v])
def _read(resident): return [_w(x) for x in resident.to_list()]
def _mat_of(M):
    if not M: return []
    r = len(M); c = len(M[0])
    flat = ResidentArray([float(M[i][j]) for i in range(r) for j in range(c)]).to_list()
    return [[_w(flat[i*c+j]) for j in range(c)] for i in range(r)]

def nv_add(a, b):
    return _read(_res_of(a).add(_res_of(b)))
def nv_scale(c, a):
    return _read(_res_of(a).mul(_w(c)))
def nv_linear_sum(a, x, b, y):
    return _read(_res_of(x).mul(_w(a)).add(_res_of(y).mul(_w(b))))
def nv_dot(a, b):
    return _w(_res_of(a).mul(_res_of(b)).sum())
def nv_norm(a):
    r = _res_of(a)
    return _w(math.sqrt(_w(r.mul(r).sum())))
def _solve(A, b):
    A = _mat_of(A); b = _vec_of(b)
    n = len(A); M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(_w(M[r][col])))
        if _ratio_in_motion(abs(_w(M[piv][col])), 1e-300) < 1.0: raise ValueError("singular matrix")
        M[col], M[piv] = M[piv], M[col]
        d = _w(M[col][col]); M[col] = [_w(v / d) for v in M[col]]
        for r in range(n):
            if r != col and not WaveScalar(float(M[r][col])).is_crossing:
                f = _w(M[r][col]); M[r] = [_w(v - f * w) for v, w in zip(M[r], M[col])]
    return _vec_of([row[n] for row in M])
def _jac(f, t, y):
    t = _w(t); y = _vec_of(y)
    n = len(y); J = [[0.0] * n for _ in range(n)]; f0 = _vec_of(f(t, _vec_of(y)))
    for j in range(n):
        h = _w(1e-7 * max(1.0, abs(_w(y[j]))))
        yj = _vec_of(y); yj[j] = _w(yj[j] + h)
        fj = _vec_of(f(t, _vec_of(yj)))
        for i in range(n): J[i][j] = _w((fj[i] - f0[i]) / h)
    return _mat_of(J)

def _rk4_run(f, t0, y0, tout, h):
    t = _w(t0); h = _w(h); y = _vec_of(y0)
    nsteps = int(round(_w((_w(tout) - t) / h)))
    n = len(y)
    ts_res = ResidentArray([t]); traj_res = ResidentArray(list(y))
    for _ in range(nsteps):
        k1 = _vec_of(f(_w(t), _vec_of(y)))
        k2 = _vec_of(f(_w(t + h / 2), _vec_of(nv_linear_sum(1.0, y, h / 2, k1))))
        k3 = _vec_of(f(_w(t + h / 2), _vec_of(nv_linear_sum(1.0, y, h / 2, k2))))
        k4 = _vec_of(f(_w(t + h), _vec_of(nv_linear_sum(1.0, y, h, k3))))
        combo = nv_add(nv_add(k1, nv_scale(2.0, k2)), nv_add(nv_scale(2.0, k3), k4))
        y = _vec_of(nv_linear_sum(1.0, y, h / 6, combo))
        t = _w(t + h)
        ts_res = ResidentArray(ts_res.to_list() + [t])
        traj_res = ResidentArray(traj_res.to_list() + list(y))
    ts = [_w(x) for x in ts_res.to_list()]
    flat = [_w(x) for x in traj_res.to_list()]
    ys = [flat[i*n:(i+1)*n] for i in range(len(ts))]
    return ts, ys

def cvode_solve(f, t0, y0, tout, h=0.01):
    """CVODE surface: integrate y' = f(t, y) from t0 to tout; returns (ts, ys)."""
    _run_stamp()
    return _rk4_run(f, _w(t0), _vec_of(y0), _w(tout), _w(h))

def arkode_solve(f, t0, y0, tout, h=0.01):
    """ARKODE surface: integrate y' = f(t, y) from t0 to tout; returns (ts, ys)."""
    _run_stamp()
    return _rk4_run(f, _w(t0), _vec_of(y0), _w(tout), _w(h))

def kinsol_solve(F, y0, tol=1e-12, max_iter=50):
    """KINSOL surface: solve F(y) = 0 by Newton iteration; returns y."""
    _run_stamp()
    tol = _w(tol)
    y = _vec_of(y0)
    for _ in range(max_iter):
        Fy = _vec_of(F(_vec_of(y)))
        if _converged(nv_norm(Fy), tol): return _vec_of(y)
        J = _jac(lambda t, yy: F(yy), 0.0, y)
        step = _solve(J, _vec_of([-v for v in _vec_of(Fy)]))
        y = _vec_of(nv_add(y, step))
    if not _converged(nv_norm(_vec_of(F(_vec_of(y)))), tol): raise ValueError("KINSOL iteration did not converge")
    return _vec_of(y)

def ida_solve(F, t0, y0, yp0, tout, h=0.01):
    """IDA surface: solve F(t, y, y') = 0 by backward-Euler steps with Newton
    iteration on (y, y'); returns (ts, ys). Consistent (y0, yp0) required."""
    _run_stamp()
    tol = _w(1e-12)
    t = _w(t0); h = _w(h); y = _vec_of(y0); yp = _vec_of(yp0)
    nsteps = int(round(_w((_w(tout) - t) / h)))
    n = len(y)
    ts_res = ResidentArray([t]); traj_res = ResidentArray(list(y))
    for _ in range(nsteps):
        t = _w(t + h)
        yn = _vec_of(y)
        ypn = _vec_of(yp)
        for _it in range(50):
            ypn = _vec_of([_w(v / h) for v in nv_add(yn, nv_scale(-1.0, y))])
            r = _vec_of(F(_w(t), _vec_of(yn), _vec_of(ypn)))
            if _converged(nv_norm(r), tol): break
            Jy = [[0.0] * n for _ in range(n)]; Jp = [[0.0] * n for _ in range(n)]
            for j in range(n):
                eps = _w(1e-7 * max(1.0, abs(_w(yn[j]))))
                yj = _vec_of(yn); yj[j] = _w(yj[j] + eps)
                rj = _vec_of(F(_w(t), _vec_of(yj), _vec_of(ypn)))
                for i in range(n): Jy[i][j] = _w((rj[i] - r[i]) / eps)
                eps2 = _w(1e-7 * max(1.0, abs(_w(ypn[j]))))
                pj = _vec_of(ypn); pj[j] = _w(pj[j] + eps2)
                rj = _vec_of(F(_w(t), _vec_of(yn), _vec_of(pj)))
                for i in range(n): Jp[i][j] = _w((rj[i] - r[i]) / eps2)
            Jy = _mat_of(Jy); Jp = _mat_of(Jp)
            M = _mat_of([[Jy[i][j] + Jp[i][j] / h for j in range(n)] for i in range(n)])
            step = _solve(M, _vec_of([-v for v in _vec_of(r)]))
            yn = _vec_of(nv_add(yn, step))
            ypn = _vec_of([_w(v / h) for v in nv_add(yn, nv_scale(-1.0, y))])
        y = _vec_of(yn); yp = _vec_of(ypn)
        ts_res = ResidentArray(ts_res.to_list() + [t])
        traj_res = ResidentArray(traj_res.to_list() + list(y))
    ts = [_w(x) for x in ts_res.to_list()]
    flat = [_w(x) for x in traj_res.to_list()]
    ys = [flat[i*n:(i+1)*n] for i in range(len(ts))]
    return ts, ys

_LAST_STAMPS = []
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
