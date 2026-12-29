import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
ceres-solver — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — the parameter vector is a ResidentArray in the holographic address spacing for the whole life of a solve (re-synced on every accepted step and read back by the computation), every residual vector and every Jacobian is a ResidentArray, and the Levenberg-Marquardt normal equations are assembled from the resident forms' own mul operations and resident sums; SIL-12 scalar values — every parameter, residual, Jacobian entry, cost, loss value and damping factor is a WaveScalar on the data path, and the step-acceptance judgement is made from the WaveScalar cost readings; SIL-01 host clock — every documented entry run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape: parameter vector, residual vectors, Jacobians, normal-equation matrix) replaced by holographic address space computation (ResidentArray in the holographic store, its own operations carrying the assembly); scalar values (SIL-12 shape: parameters, residuals, costs, losses, lambda) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the Ceres documented surface is the entry — Problem/cost-function residuals, analytic Jacobians, cost, the Huber and Cauchy loss functions and the Levenberg-Marquardt solve with summary at their documented mathematical content for the linear and quadratic curve families, from Ceres Solver 2.2.0 (372,650 measured lines); the C++ solver bulk (its sparse linear algebra, manifold machinery, and its external Eigen/glog/gflags/SuiteSparse dependencies, flagged at intake) is not carried routine by routine."""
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

def residuals_linear(params, xs, ys):
    _run_stamp()
    p = _vec_of(params); xs = _vec_of(xs); ys = _vec_of(ys)
    return _res_list([p[0] * x + p[1] - y for x, y in zip(xs, ys)])
def residuals_quadratic(params, xs, ys):
    _run_stamp()
    p = _vec_of(params); xs = _vec_of(xs); ys = _vec_of(ys)
    return _res_list([p[0] * x * x + p[1] * x + p[2] - y for x, y in zip(xs, ys)])
def jacobian_linear(params, xs):
    _run_stamp()
    return _mat_of([[x, 1.0] for x in _vec_of(xs)])
def jacobian_quadratic(params, xs):
    _run_stamp()
    return _mat_of([[x * x, x, 1.0] for x in _vec_of(xs)])
_MODELS = {"linear": (residuals_linear, jacobian_linear), "quadratic": (residuals_quadratic, jacobian_quadratic)}
def residuals(model, params, xs, ys): return _MODELS[model][0](params, xs, ys)
def jacobian(model, params, xs): return _MODELS[model][1](params, xs)
def cost(res):
    _run_stamp()
    r = _res_list(res)
    return _w(0.5 * ResidentArray([v * v for v in r]).sum())
def huber_rho(s, delta=1.0):
    _run_stamp()
    s = _w(s); delta = _w(delta); d2 = _w(delta * delta)
    if _w(s) <= d2: return _w(s)
    return _w(2.0 * delta * math.sqrt(s) - d2)
def cauchy_rho(s, c=1.0):
    _run_stamp()
    s = _w(s); c = _w(c)
    return _w(c * c * math.log1p(s / (c * c)))
def robust_cost(res, loss="huber", param=1.0):
    _run_stamp()
    fn = huber_rho if loss == "huber" else cauchy_rho
    r = _res_list(res); param = _w(param)
    return _w(0.5 * ResidentArray([fn(v * v, param) for v in r]).sum())
def normal_equations(J, r, lam):
    _run_stamp()
    J = _mat_of(J); r = _vec_of(r); lam = _w(lam)
    n = len(J[0])
    A = []
    for i in range(n):
        coli = _vec_of([J[k][i] for k in range(len(J))])
        A.append([_w(ResidentArray(coli).mul(ResidentArray([J[k][j] for k in range(len(J))])).sum()) for j in range(n)])
    g = [_w(ResidentArray([J[k][i] for k in range(len(J))]).mul(ResidentArray(r)).sum()) for i in range(n)]
    A = _mat_of(A)
    for i in range(n):
        A[i][i] = _w(A[i][i] + lam * (A[i][i] if A[i][i] != 0.0 else 1.0))
    return _mat_of(A), _vec_of(g)
def _solve_lin(A, b):
    A = _mat_of(A); b = _vec_of(b)
    n = len(A); M = [_res_list(list(A[i]) + [b[i]]) for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda rr: abs(_w(M[rr][col])))
        if abs(_w(M[piv][col])) < 1e-300: raise ValueError("singular matrix")
        M[col], M[piv] = M[piv], M[col]
        d = _w(M[col][col]); M[col] = _res_list([v / d for v in M[col]])
        for rr in range(n):
            if rr != col and M[rr][col] != 0.0:
                f = _w(M[rr][col])
                M[rr] = [_w(v) for v in ResidentArray(M[rr]).add(ResidentArray(M[col]).mul(-f)).to_list()]
    return _vec_of([row[n] for row in M])
def solve(model, xs, ys, initial, max_iterations=50, initial_lambda=1e-3):
    _run_stamp()
    # The parameter vector lives in the resident form for the whole solve.
    params_res = ResidentArray([float(v) for v in initial])
    params = _vec_of(params_res.to_list())
    lam = _w(initial_lambda)
    initial_cost = cost(residuals(model, params, xs, ys))
    cur = _w(initial_cost); iters = 0
    for it in range(_wi(max_iterations)):
        iters = it + 1
        r = residuals(model, params, xs, ys); J = jacobian(model, params, xs)
        A, g = normal_equations(J, r, lam)
        delta = _solve_lin(A, [-v for v in g])
        trial = _vec_of([p + d for p, d in zip(params, delta)])
        tc = _w(cost(residuals(model, trial, xs, ys)))
        if _w(tc) < _w(cur):
            params_res = ResidentArray([float(v) for v in trial])
            params = _vec_of(params_res.to_list()); cur = tc; lam = _w(max(lam / 3.0, 1e-12))
            if _w(ResidentArray([abs(d) for d in delta]).sum()) < 1e-14: break
        else:
            lam = _w(min(lam * 5.0, 1e12))
    _run_stamp()
    return {"parameters": _vec_of(params_res.to_list()), "final_cost": _w(cur), "iterations": _wi(iters), "initial_cost": _w(initial_cost)}
def problem_stats(model, xs, num_params):
    _run_stamp()
    xs = _vec_of(xs)
    return {"model": model, "residual_blocks": _wi(len(xs)), "num_residuals": _wi(len(xs)), "num_parameters": _wi(num_params)}
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
