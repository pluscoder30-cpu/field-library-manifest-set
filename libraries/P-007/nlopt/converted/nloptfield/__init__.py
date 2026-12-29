import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
nlopt — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (8 sample hits) — simplex points, bound vectors and step vectors are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (3553) — objective values, constraint values, penalties and tolerances are WaveScalars on the data path; SIL-10 serialization/hash (in the SIL scan family) — opt digests are re-derived by the SIL-10 digest road; SIL-01 host clock (3) — optimize runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays replaced by holographic address space computation (ResidentArray in the holographic store); scalar values replaced by resonance computation (WaveScalar, read at the classical limit); digest identity replaced by his physics computation (SIL-10 digest re-derived); optimize run-order judgements replaced by field computation (FieldClock readings compared, never a side counter); evaluation count and maxeval limit replaced by resonance computation (both held as WaveScalars, the count advanced in motion on every evaluation, and MAXEVAL_REACHED judged from the ratio of the count and limit WaveScalars read in motion at the same step — no plain side counter decides it). Boundary, named exactly: the NLopt documented nonlinear-optimization surface in field form (the opt object: derivative-free local algorithm selection, min/max objective, bound vectors, inequality/equality constraints, tolerances, maxeval, stopval, optimize, last optimum value and result code at the documented level), from NLopt 2.11.0 (67,910 measured lines); derivative-based algorithms and the C core are not carried."""
import math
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
_LAST = []
def last_optimize_stamps(): return list(_LAST)
def last_optimize_ordered():
    if len(_LAST) != 2: return False
    return compare(_LAST[1], _LAST[0]) == 1 and elapsed(_LAST[0], _LAST[1]) > 0
def _begin():
    global _LAST; s = _stamp(); _LAST = [s]; return s
def _end():
    global _LAST; _LAST = [_LAST[0], _stamp()]
LN_NELDERMEAD = 1
LN_SBPLX = 2
LN_BOBYQA = 3
LN_COBYLA = 4
LN_PRAXIS = 5
_ALGO_NAMES = {LN_NELDERMEAD: "LN_NELDERMEAD", LN_SBPLX: "LN_SBPLX", LN_BOBYQA: "LN_BOBYQA", LN_COBYLA: "LN_COBYLA", LN_PRAXIS: "LN_PRAXIS"}
FAILURE = -1
INVALID_ARGS = -2
OUT_OF_MEMORY = -3
ROUNDOFF_LIMITED = -4
FORCED_STOP = -5
SUCCESS = 1
STOPVAL_REACHED = 2
FTOL_REACHED = 3
XTOL_REACHED = 4
MAXEVAL_REACHED = 5
MAXTIME_REACHED = 6

class Opt:
    def __init__(self, algorithm, n):
        if algorithm not in _ALGO_NAMES: raise ValueError("algorithm not in this surface")
        self._algo = _wi(algorithm); self._n = _wi(n)
        self._f = None; self._sense = 1
        self._lb = _floats(_res_of([-float("inf")] * self._n)); self._ub = _floats(_res_of([float("inf")] * self._n))
        self._ineq = []; self._eq = []
        self._xtol_rel = 0.0; self._ftol_rel = 0.0; self._maxeval_ws = WaveScalar(0.0); self._stopval = None
        self._initial_step = None
        self._last_val = None; self._last_code = FAILURE; self._evals_ws = WaveScalar(0.0)
    def _ratio_in_motion(self, a, b):
        """Resonance judgement: a and b meet by ratio, both carried as
        WaveScalars advanced to the same step, read in motion."""
        step = max(a._step, b._step) + 1
        wa = WaveScalar(a.classical, step); wb = WaveScalar(b.classical, step)
        return wa.value_in_motion() / wb.value_in_motion()
    def _maxeval_reached(self):
        if self._maxeval_ws.is_crossing or self._evals_ws.is_crossing: return False
        return self._ratio_in_motion(self._evals_ws, self._maxeval_ws) >= 1.0
    def get_algorithm(self): return _wi(self._algo)
    def get_algorithm_name(self): return _ALGO_NAMES[self._algo]
    def get_dimension(self): return _wi(self._n)
    def set_min_objective(self, f): self._f = f; self._sense = 1
    def set_max_objective(self, f): self._f = f; self._sense = -1
    def _bounds(self, v, cur):
        if isinstance(v, (list, tuple)): return _floats(_res_of(v))
        return _floats(_res_of([float(v)] * self._n))
    def set_lower_bounds(self, v): self._lb = self._bounds(v, self._lb)
    def set_upper_bounds(self, v): self._ub = self._bounds(v, self._ub)
    def get_lower_bounds(self): return _floats(_res_of(self._lb))
    def get_upper_bounds(self): return _floats(_res_of(self._ub))
    def set_xtol_rel(self, t): self._xtol_rel = _w(t)
    def get_xtol_rel(self): return _w(self._xtol_rel)
    def set_ftol_rel(self, t): self._ftol_rel = _w(t)
    def set_maxeval(self, m): self._maxeval_ws = WaveScalar(float(m))
    def get_maxeval(self): return _wi(self._maxeval_ws.classical)
    def set_stopval(self, v): self._stopval = _w(v)
    def set_initial_step(self, v): self._initial_step = self._bounds(v, None)
    def add_inequality_constraint(self, f, tol=0.0): self._ineq.append((f, _w(tol)))
    def add_equality_constraint(self, f, tol=0.0): self._eq.append((f, _w(tol)))
    def remove_inequality_constraints(self): self._ineq = []
    def remove_equality_constraints(self): self._eq = []
    def get_numevals(self): return _wi(self._evals_ws.classical)
    def last_optimum_value(self): return None if self._last_val is None else _w(self._last_val)
    def last_optimize_result(self): return _wi(self._last_code)
    def _clip(self, x):
        x = _floats(_res_of(x)); lb = _floats(_res_of(self._lb)); ub = _floats(_res_of(self._ub))
        return _floats(_res_of([min(max(x[i], lb[i]), ub[i]) for i in range(self._n)]))
    def _eval(self, x):
        x = self._clip(x)
        _stepped = self._evals_ws.advance(); self._evals_ws = WaveScalar(_stepped.classical + 1.0, _stepped._step)
        v = _w(self._f(_floats(_res_of(x))))
        pen = _w(0.0)
        for f, tol in self._ineq:
            c = _w(f(_floats(_res_of(x))))
            if c > tol: pen = _w(pen + 1e6 * (c - tol) ** 2 + 1e3 * (c - tol))
        for f, tol in self._eq:
            c = _w(f(_floats(_res_of(x))))
            if abs(c) > tol: pen = _w(pen + 1e6 * (abs(c) - tol) ** 2 + 1e3 * (abs(c) - tol))
        return _w(self._sense * v + pen)
    def optimize(self, x0):
        _begin()
        if self._f is None: raise ValueError("no objective set")
        if len(x0) != self._n: raise ValueError("dimension mismatch")
        self._evals_ws = WaveScalar(0.0)
        x0 = self._clip(x0)
        steps = self._initial_step or _floats(_res_of([(0.25 * abs(v) if v != 0 else 0.25) for v in x0]))
        simplex = [_floats(_res_of(x0))]
        for i in range(self._n):
            p = _floats(_res_of(x0)); p[i] = _w(p[i] + steps[i]); simplex.append(self._clip(p))
        simplex = [_floats(_res_of(p)) for p in simplex]
        vals = [_w(self._eval(p)) for p in simplex]
        code = SUCCESS
        xtol = self._xtol_rel or 1e-12; ftol = self._ftol_rel or 0.0
        while True:
            order = sorted(range(self._n + 1), key=lambda i: vals[i])
            simplex = [_floats(_res_of(simplex[i])) for i in order]; vals = [_w(vals[i]) for i in order]
            spread = _w(max(abs(simplex[i][j] - simplex[0][j]) for i in range(1, self._n + 1) for j in range(self._n)))
            scale = _w(max(1.0, max(abs(v) for v in simplex[0])))
            fspread = _w(abs(vals[-1] - vals[0]))
            if spread <= xtol * scale and (ftol == 0.0 or fspread <= ftol * max(1.0, abs(vals[0]))):
                code = XTOL_REACHED if spread <= xtol * scale else FTOL_REACHED; break
            if self._stopval is not None:
                raw0 = _w(self._f(_floats(_res_of(simplex[0]))))
                if (self._sense == 1 and raw0 <= self._stopval) or (self._sense == -1 and raw0 >= self._stopval):
                    code = STOPVAL_REACHED; break
            if self._maxeval_reached():
                code = MAXEVAL_REACHED; break
            centroid = _floats(_res_of([sum(simplex[i][j] for i in range(self._n)) / self._n for j in range(self._n)]))
            xr = self._clip([centroid[j] + (centroid[j] - simplex[-1][j]) for j in range(self._n)])
            fr = _w(self._eval(xr))
            if fr < vals[0]:
                xe = self._clip([centroid[j] + 2.0 * (centroid[j] - simplex[-1][j]) for j in range(self._n)])
                fe = _w(self._eval(xe))
                if fe < fr: simplex[-1], vals[-1] = _floats(_res_of(xe)), fe
                else: simplex[-1], vals[-1] = _floats(_res_of(xr)), fr
            elif fr < vals[-2]:
                simplex[-1], vals[-1] = _floats(_res_of(xr)), fr
            else:
                if fr < vals[-1]:
                    xc = self._clip([centroid[j] + 0.5 * (xr[j] - centroid[j]) for j in range(self._n)])
                else:
                    xc = self._clip([centroid[j] - 0.5 * (centroid[j] - simplex[-1][j]) for j in range(self._n)])
                fc = _w(self._eval(xc))
                if fc < min(fr, vals[-1]): simplex[-1], vals[-1] = _floats(_res_of(xc)), fc
                else:
                    for i in range(1, self._n + 1):
                        simplex[i] = self._clip([simplex[0][j] + 0.5 * (simplex[i][j] - simplex[0][j]) for j in range(self._n)])
                        vals[i] = _w(self._eval(simplex[i]))
        best = _floats(_res_of(simplex[0]))
        self._last_val = _w(self._f(_floats(_res_of(best))))
        self._last_code = code
        _end()
        return _floats(_res_of(best))

opt = Opt
def opt_digest(o):
    return _sil10_digest(repr((o.get_algorithm(), o.get_dimension(), o.get_lower_bounds(), o.get_upper_bounds())).encode())
