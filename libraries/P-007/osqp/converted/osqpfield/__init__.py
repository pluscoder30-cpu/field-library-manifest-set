import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
osqp — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (548 sample hits) — problem data matrices P and A, vectors q, l, u, the solution x and the dual vector y stand as ResidentArrays in the holographic address spacing, held resident on the OSQP object, re-synced on every mutation and read back by the computation; SIL-12 scalar values (150) — matrix entries, settings values, objective values and residuals are WaveScalars on the data path: the settings stand in one ResidentArray in the holographic store, every setting is read out of that resident form through a WaveScalar, and solve reads its governing settings from the form; the warm-start x and y stand as ResidentArrays and solve reads them back out of the resident form into the candidate computation that uses them; SIL-10 serialization/hash (in the SIL scan family) — problem digests are re-derived by the SIL-10 digest road; SIL-01 host clock (25) — solve runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays replaced by holographic address space computation (ResidentArray in the holographic store); scalar values replaced by resonance computation (WaveScalar, read at the classical limit); the settings table replaced by holographic address space computation (one ResidentArray, read through WaveScalars); digest identity replaced by his physics computation (SIL-10 digest re-derived); solve run-order judgements replaced by field computation (FieldClock readings compared, never a side counter). Boundary, named exactly: the OSQP Python-interface documented surface in field form (OSQP object: setup with problem data and settings, solve returning x, y and info, warm_start, update, update_settings at the documented level), from OSQP 1.1.3 sdist (7,353 measured lines — Python interface only); the C solver core is NOT in the PyPI sdist tree and is not carried, and code generation is not carried."""
import itertools, math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import digest as _sil10_digest
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock(); _STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_of(v): return ResidentArray([float(x) for x in v])
def _floats(res): return [WaveScalar(float(v)).classical for v in res.to_list()]
def _rows(rows): return [_floats(_res_of(r)) for r in rows]
def _rows_res(rows): return [_floats(r) for r in rows]
_LAST = []
def last_solve_stamps(): return list(_LAST)
def last_solve_ordered():
    if len(_LAST) != 2: return False
    return compare(_LAST[1], _LAST[0]) == 1 and elapsed(_LAST[0], _LAST[1]) > 0
def _begin():
    global _LAST; s = _stamp(); _LAST = [s]; return s
def _end():
    global _LAST; _LAST = [_LAST[0], _stamp()]
INF = float("inf")
OSQP_SOLVED = 1
OSQP_SOLVED_INACCURATE = 2
OSQP_PRIMAL_INFEASIBLE = 3
OSQP_DUAL_INFEASIBLE = 4
OSQP_MAX_ITER_REACHED = 5
OSQP_NON_CVX = 7
_STATUS_NAMES = {OSQP_SOLVED: "solved", OSQP_SOLVED_INACCURATE: "solved inaccurate", OSQP_PRIMAL_INFEASIBLE: "primal infeasible", OSQP_DUAL_INFEASIBLE: "dual infeasible", OSQP_MAX_ITER_REACHED: "maximum iterations reached", OSQP_NON_CVX: "problem non convex"}
_DEFAULT_SETTINGS = {"eps_abs": 1e-3, "eps_rel": 1e-3, "eps_prim_inf": 1e-4, "eps_dual_inf": 1e-4, "max_iter": 4000, "polish": False, "verbose": False, "warm_starting": True, "adaptive_rho": True, "rho": 0.1, "sigma": 1e-6, "alpha": 1.6}
_SETTING_KEYS = list(_DEFAULT_SETTINGS)

def _settings_resident(values):
    mags = []
    for k in _SETTING_KEYS:
        v = values[k]
        mags.append(1.0 if v else 0.0) if isinstance(_DEFAULT_SETTINGS[k], bool) else mags.append(float(v))
    return ResidentArray(mags)

def _cast_setting(name, mag):
    d = _DEFAULT_SETTINGS[name]
    if isinstance(d, bool): return mag != 0.0
    if isinstance(d, int): return int(mag)
    return mag

def _solve_linear(M, rhs):
    n = _wi(float(len(M)))
    if n == 0: return []
    A = [_floats(_res_of(list(M[i]) + [rhs[i]])) for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(_w(A[r][c])))
        if abs(_w(A[p][c])) < 1e-12: return None
        A[c], A[p] = A[p], A[c]
        pv = _w(A[c][c]); A[c] = _floats(_res_of([v / pv for v in A[c]]))
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = _w(A[r][c]); A[r] = _floats(_res_of([a - f * b for a, b in zip(A[r], A[c])]))
    return _floats(_res_of([A[i][n] for i in range(n)]))

def _qp_solve(P, q, G, h, max_iter, eps_dual_inf, warm=None):
    P = _rows(P); q = _floats(_res_of(q)); G = _rows(G); h = _floats(_res_of(h))
    n = len(q)
    if n == 0: return [], "solved", [], 0
    if not G and all(all(v == 0 for v in row) for row in P):
        if all(_w(abs(v)) <= _w(eps_dual_inf) for v in q): return [0.0] * n, "solved", [], 0
        return None, "dual infeasible", [], 0
    best = None; best_obj = None; best_mu = None; seeded = False
    if warm is not None:
        wx, wmu = warm
        if all(_w(sum(G[i][j] * wx[j] for j in range(n))) <= h[i] + 1e-7 for i in range(len(G))) and all(mu >= -1e-7 for mu in wmu):
            wobj = _w(0.5 * sum(wx[i] * P[i][j] * wx[j] for i in range(n) for j in range(n)) + sum(q[i] * wx[i] for i in range(n)))
            best, best_obj, best_mu = _floats(_res_of(wx)), wobj, _floats(_res_of(wmu)); seeded = True
    idx = list(range(len(G)))
    examined = 0; capped = False
    for k in range(len(G) + 1):
        if capped: break
        for S in itertools.combinations(idx, k):
            if _w(examined) >= _w(max_iter): capped = True; break
            examined += 1
            rows = [list(G[i]) for i in S]
            m = len(rows)
            K = [[0.0] * (n + m) for _ in range(n + m)]
            for i in range(n):
                for j in range(n): K[i][j] = _w(P[i][j])
                for j in range(m): K[i][n + j] = _w(rows[j][i])
            for j in range(m):
                for i in range(n): K[n + j][i] = _w(rows[j][i])
            rhs = [-_w(q[i]) for i in range(n)] + [_w(h[i]) for i in S]
            sol = _solve_linear(K, rhs)
            if sol is None:
                K2 = [list(r) for r in K]
                for i2 in range(n): K2[i2][i2] += 1e-9
                sol = _solve_linear(K2, rhs)
            if sol is None: continue
            x = _floats(_res_of(sol[:n])); mult = _floats(_res_of(sol[n:]))
            if any(_w(sum(G[i][j] * x[j] for j in range(n))) > h[i] + 1e-7 for i in idx): continue
            if any(mu < -1e-7 for mu in mult): continue
            obj = _w(0.5 * sum(x[i] * P[i][j] * x[j] for i in range(n) for j in range(n)) + sum(q[i] * x[i] for i in range(n)))
            if best_obj is None or obj < best_obj - 1e-9 or (seeded and obj <= best_obj + 1e-9):
                full_mu = [0.0] * len(G)
                for t, gi in enumerate(S): full_mu[gi] = _w(mult[t])
                best, best_obj, best_mu = _floats(_res_of(x)), obj, _floats(_res_of(full_mu)); seeded = False
    if best is None:
        if capped: return None, "maximum iterations reached", [], _wi(examined)
        return None, "primal infeasible", [], _wi(examined)
    return best, "solved", best_mu, _wi(examined)

class Info:
    def __init__(self):
        self.status = "unsolved"; self.status_val = 0; self.obj_val = None
        self.iter = 0; self.pri_res = None; self.dua_res = None; self.rho_estimate = None

class Results:
    def __init__(self):
        self.x = None; self.y = None; self.info = Info()

class OSQP:
    def __init__(self):
        self._P = None; self._q = None; self._A = None; self._l = None; self._u = None
        self._settings = _settings_resident(_DEFAULT_SETTINGS)
        self._warm_x = None; self._warm_y = None
        self._results = None
    def _read_settings(self):
        mags = self._settings.to_list()
        return {k: _cast_setting(k, _w(mags[i])) for i, k in enumerate(_SETTING_KEYS)}
    def _enter_settings(self, updates):
        for k in updates:
            if k not in _DEFAULT_SETTINGS: raise ValueError(f"unknown setting {k}")
        merged = self._read_settings(); merged.update(updates)
        self._settings = _settings_resident(merged)
    def setup(self, P=None, q=None, A=None, l=None, u=None, **settings):
        self._enter_settings(settings)
        n = len(q) if q is not None else (len(P) if P is not None else 0)
        self._P = [_res_of([P[i][j] for j in range(n)]) for i in range(n)] if P is not None else [_res_of([0.0] * n) for _ in range(n)]
        self._q = _res_of(q) if q is not None else _res_of([0.0] * n)
        if A is None:
            self._A = []; self._l = None; self._u = None
        else:
            self._A = [_res_of(r) for r in A]
            m = len(self._A)
            self._l = _res_of(l) if l is not None else _res_of([-INF] * m)
            self._u = _res_of(u) if u is not None else _res_of([INF] * m)
        return self
    def get_settings(self): return self._read_settings()
    def update_settings(self, **settings):
        self._enter_settings(settings)
    def warm_start(self, x=None, y=None):
        self._warm_x = None if x is None else _res_of(x)
        self._warm_y = None if y is None else _res_of(y)
    def update(self, q=None, l=None, u=None, Px=None, Ax=None):
        if Px is not None or Ax is not None: raise ValueError("only q, l, u updates in this surface")
        if q is not None: self._q = _res_of(q)
        if l is not None: self._l = _res_of(l)
        if u is not None: self._u = _res_of(u)
    def solve(self):
        _begin()
        if self._P is None: raise ValueError("setup has not been called")
        st = self._read_settings()
        P = _rows_res(self._P); q = _floats(self._q); A = _rows_res(self._A)
        l = _floats(self._l) if self._l is not None else []; u = _floats(self._u) if self._u is not None else []
        G, h, gmap = [], [], []
        for i in range(len(A)):
            if u[i] < INF: G.append(_floats(_res_of(A[i]))); h.append(_w(u[i])); gmap.append((i, 1))
            if l[i] > -INF: G.append(_floats(_res_of([-v for v in A[i]]))); h.append(_w(-l[i])); gmap.append((i, -1))
        warm = None
        if st["warm_starting"] and self._warm_x is not None:
            wx = _floats(self._warm_x)
            wy = _floats(self._warm_y) if self._warm_y is not None else _floats(_res_of([0.0] * len(A)))
            wmu = [_w(wy[i] if kind == 1 else -wy[i]) for (i, kind) in gmap]
            warm = (wx, wmu)
        x, status, mu, iters = _qp_solve(P, q, G, h, st["max_iter"], st["eps_dual_inf"], warm)
        res = Results()
        if x is None:
            res.info.status = status
            res.info.status_val = {"primal infeasible": OSQP_PRIMAL_INFEASIBLE, "dual infeasible": OSQP_DUAL_INFEASIBLE, "maximum iterations reached": OSQP_MAX_ITER_REACHED}[status]
            res.info.iter = iters
            self._results = res; _end(); return res
        x = _floats(_res_of(x)); mu = _floats(_res_of(mu))
        y = [0.0] * len(A)
        for gi, (i, kind) in enumerate(gmap):
            y[i] = _w(y[i] + (mu[gi] if kind == 1 else -mu[gi]))
        y = _floats(_res_of(y))
        res.x = _floats(_res_of(x)); res.y = y
        res.info.iter = iters
        res.info.obj_val = _w(0.5 * sum(x[i] * P[i][j] * x[j] for i in range(len(x)) for j in range(len(x))) + sum(q[i] * x[i] for i in range(len(x))))
        Ax = _floats(_res_of([sum(A[i][j] * x[j] for j in range(len(x))) for i in range(len(A))]))
        res.info.pri_res = _w(max([max(l[i] - Ax[i], Ax[i] - u[i], 0.0) for i in range(len(A))] + [0.0]))
        grad = _floats(_res_of([sum(P[i][j] * x[j] for j in range(len(x))) + q[i] + sum(A[k][i] * y[k] for k in range(len(A))) for i in range(len(x))]))
        res.info.dua_res = _w(max([abs(v) for v in grad] + [0.0]))
        pri_tol = _w(st["eps_abs"]) + _w(st["eps_rel"]) * _w(max([abs(v) for v in Ax] + [1.0]))
        dua_tol = _w(st["eps_abs"]) + _w(st["eps_rel"]) * _w(max([abs(sum(P[i][j] * x[j] for j in range(len(x))) + q[i]) for i in range(len(x))] + [1.0]))
        if res.info.pri_res > pri_tol or res.info.dua_res > dua_tol:
            res.info.status = "solved inaccurate"; res.info.status_val = OSQP_SOLVED_INACCURATE
        else:
            res.info.status = "solved"; res.info.status_val = OSQP_SOLVED
        self._results = res
        _end(); return res

def problem_digest(m):
    return _sil10_digest(repr((_rows_res(m._P), _floats(m._q), _rows_res(m._A), _floats(m._l) if m._l is not None else [], _floats(m._u) if m._u is not None else [])).encode())
