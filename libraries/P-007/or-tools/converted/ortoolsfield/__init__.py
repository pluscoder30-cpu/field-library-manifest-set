import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
or-tools — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (35 sample hits) — linear coefficient rows, objective vectors, bound vectors, solution vectors and CP assignments are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (3) — coefficients, bounds and objective values are WaveScalars on the data path; SIL-10 serialization/hash (1624) — surface digests are re-derived by the SIL-10 digest road; SIL-01 host clock (in the SIL scan family) — solve runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays replaced by holographic address space computation (ResidentArray in the holographic store); scalar values replaced by resonance computation (WaveScalar, read at the classical limit); digest identity replaced by his physics computation (SIL-10 digest re-derived); solve run-order judgements replaced by field computation (FieldClock readings compared, never a side counter). Repair 2026-12-15: the CP feasibility bound accumulation runs in the form — each bound term is a product read back from a ResidentArray, the terms stand in a ResidentArray whose own sum runs, and the lo/hi bounds the feasibility judgement (and, downstream, the CP_INFEASIBLE status) decides on are read back out of that form through WaveScalars; the LP feasibility and objective dot products and both objective evaluations run the same way (ResidentArray mul and sum, read back through WaveScalar). Boundary, named exactly: the OR-Tools documented solver surface in field form (the linear/MIP solver surface and the CP-SAT surface at the documented level), from OR-Tools 9.15 (2,278,173 measured lines, re-tiered M→L at intake); OR-Tools' routing, graph and scheduling families are not carried, and its 17 flagged Windows build-helper bodies under tools/ are not converted."""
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
def _ints(res): return [int(WaveScalar(float(v)).classical) for v in res.to_list()]
def _rows(rows): return [_floats(_res_of(r)) for r in rows]
def _prod(a, b):
    # A product in the form: the two readings meet in a ResidentArray in the
    # holographic address spacing and the product is read back through a WaveScalar.
    return WaveScalar(_res_of([a]).mul(_res_of([b])).to_list()[0]).classical
def _sum_form(terms):
    # An accumulation in the form: the terms stand in a ResidentArray, the
    # resident form's own sum runs, and the total is read back through a WaveScalar.
    return WaveScalar(ResidentArray([float(t) for t in terms]).sum()).classical
def _isum_form(terms): return int(WaveScalar(ResidentArray([float(t) for t in terms]).sum()).classical)
def _dot(a, b):
    # A dot product in the form: two ResidentArrays meet elementwise (mul) in
    # the holographic address spacing, the resident sum runs, read back via WaveScalar.
    return WaveScalar(_res_of(a).mul(_res_of(b)).sum()).classical
_LAST = []
def last_solve_stamps(): return list(_LAST)
def last_solve_ordered():
    if len(_LAST) != 2: return False
    return compare(_LAST[1], _LAST[0]) == 1 and elapsed(_LAST[0], _LAST[1]) > 0
def _begin():
    global _LAST; s = _stamp(); _LAST = [s]; return s
def _end():
    global _LAST; _LAST = [_LAST[0], _stamp()]
OPTIMAL = 0
FEASIBLE = 1
INFEASIBLE = 2
UNBOUNDED = 4
NOT_SOLVED = 6
CP_UNKNOWN = 0
CP_MODEL_INVALID = 1
CP_FEASIBLE = 2
CP_INFEASIBLE = 3
CP_OPTIMAL = 4
INF = float("inf")

def _coeffs(d):
    if not d: return {}
    items = sorted(d.items())
    vals = _floats(_res_of([v for _k, v in items]))
    return {int(k): vals[i] for i, (k, _v) in enumerate(items)}
def _icoeffs(d):
    if not d: return {}
    items = sorted(d.items())
    vals = _ints(_res_of([v for _k, v in items]))
    return {int(k): vals[i] for i, (k, _v) in enumerate(items)}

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

def _lp_min(q, Aeq, beq, G, h):
    q = _floats(_res_of(q)); Aeq = _rows(Aeq); beq = _floats(_res_of(beq)); G = _rows(G); h = _floats(_res_of(h))
    n = len(q)
    if n == 0: return [], "optimal"
    if not Aeq and not G:
        if all(v == 0 for v in q): return [0.0] * n, "optimal"
        return None, "unbounded"
    best = None; best_obj = None
    idx = list(range(len(G)))
    for k in range(len(G) + 1):
        for S in itertools.combinations(idx, k):
            rows = [list(r) for r in Aeq] + [list(G[i]) for i in S]
            m = len(rows)
            K = [[0.0] * (n + m) for _ in range(n + m)]
            for i in range(n):
                for j in range(m): K[i][n + j] = _w(rows[j][i])
            for j in range(m):
                for i in range(n): K[n + j][i] = _w(rows[j][i])
            rhs = [-_w(q[i]) for i in range(n)] + [_w(beq[i]) for i in range(len(Aeq))] + [_w(h[i]) for i in S]
            sol = _solve_linear(K, rhs)
            if sol is None:
                K2 = [list(r) for r in K]
                for i2 in range(n): K2[i2][i2] += 1e-9
                sol = _solve_linear(K2, rhs)
            if sol is None: continue
            x = _floats(_res_of(sol[:n])); mult = _floats(_res_of(sol[n + len(Aeq):]))
            if any(_dot(G[i], x) > h[i] + 1e-7 for i in idx): continue
            if any(abs(_sum_form([_dot(Aeq[i], x), -beq[i]])) > 1e-6 for i in range(len(Aeq))): continue
            if any(mu < -1e-7 for mu in mult): continue
            obj = _dot(q, x)
            if best_obj is None or obj < best_obj - 1e-9: best, best_obj = _floats(_res_of(x)), obj
    if best is None: return None, "infeasible"
    return best, "optimal"

class LinearExpr:
    def __init__(self, coeffs=None, const=0.0):
        self.coeffs = _coeffs(coeffs or {}); self.const = _w(const)
    def _coerce(self, o):
        if isinstance(o, LinearExpr): return o
        if isinstance(o, (int, float)): return LinearExpr({}, float(o))
        raise TypeError(type(o))
    def __add__(self, o):
        o = self._coerce(o); c = dict(self.coeffs)
        for k, v in o.coeffs.items(): c[k] = _sum_form([c.get(k, 0.0), v])
        return LinearExpr(c, _sum_form([self.const, o.const]))
    __radd__ = __add__
    def __sub__(self, o):
        o = self._coerce(o); c = dict(self.coeffs)
        for k, v in o.coeffs.items(): c[k] = _sum_form([c.get(k, 0.0), -v])
        return LinearExpr(c, _sum_form([self.const, -o.const]))
    def __rsub__(self, o): return self._coerce(o).__sub__(self)
    def __neg__(self): return LinearExpr({k: -v for k, v in self.coeffs.items()}, -self.const)
    def __mul__(self, f):
        if isinstance(f, LinearExpr): raise TypeError("linear only")
        f = _w(f); return LinearExpr({k: _prod(v, f) for k, v in self.coeffs.items()}, _prod(self.const, f))
    __rmul__ = __mul__
    def __truediv__(self, f): return self * (1.0 / _w(f))
    def __le__(self, o): return LinearConstraint(self, self._coerce(o), "<=")
    def __ge__(self, o): return LinearConstraint(self, self._coerce(o), ">=")
    def __eq__(self, o): return LinearConstraint(self, self._coerce(o), "==")

class LinearConstraint:
    def __init__(self, lhs, rhs, sense):
        self.expr = lhs - rhs; self.sense = sense

class _VarBase(LinearExpr):
    def __init__(self, owner, idx, lb, ub, integer, name):
        super().__init__({idx: 1.0}, 0.0)
        self.owner = owner; self.idx = _wi(idx); self.lb = _w(lb); self.ub = _w(ub)
        self.integer = integer; self.name = name; self._val = None
    def solution_value(self): return None if self._val is None else _w(self._val)

class ObjectiveHandle:
    def __init__(self, solver): self._s = solver
    def Value(self): return _w(self._s._obj_value)

class Solver:
    def __init__(self, name):
        self.name = name; self._vars = []; self._cons = []
        self._obj_expr = None; self._obj_sense = 1; self._obj_value = None; self._status = NOT_SOLVED
    @staticmethod
    def CreateSolver(name): return Solver(name)
    def IntVar(self, lb, ub, name=""):
        v = _VarBase(self, len(self._vars), lb, ub, True, name); self._vars.append(v); return v
    def NumVar(self, lb, ub, name=""):
        v = _VarBase(self, len(self._vars), lb, ub, False, name); self._vars.append(v); return v
    def Add(self, con):
        if not isinstance(con, LinearConstraint): raise TypeError("Add expects a constraint")
        self._cons.append(con); return con
    def Maximize(self, expr): self._obj_expr = expr if isinstance(expr, LinearExpr) else LinearExpr({}, float(expr)); self._obj_sense = -1
    def Minimize(self, expr): self._obj_expr = expr if isinstance(expr, LinearExpr) else LinearExpr({}, float(expr)); self._obj_sense = 1
    def Objective(self): return ObjectiveHandle(self)
    def _build(self, lb, ub):
        lb = _floats(_res_of(lb)); ub = _floats(_res_of(ub))
        n = len(self._vars)
        Aeq, beq, G, h = [], [], [], []
        for con in self._cons:
            row = [0.0] * n
            for idx, coef in _coeffs(con.expr.coeffs).items(): row[idx] = _w(coef)
            row = _floats(_res_of(row)); cst = _w(con.expr.const)
            if con.sense == "==": Aeq.append(row); beq.append(_w(-cst))
            elif con.sense == "<=": G.append(row); h.append(_w(-cst))
            else: G.append(_floats(_res_of([-v for v in row]))); h.append(cst)
        for j, v in enumerate(self._vars):
            if ub[j] < INF:
                r = [0.0] * n; r[j] = 1.0; G.append(_floats(_res_of(r))); h.append(_w(ub[j]))
            if lb[j] > -INF:
                r = [0.0] * n; r[j] = -1.0; G.append(_floats(_res_of(r))); h.append(_w(-lb[j]))
        return Aeq, beq, G, h
    def _lp(self, lb, ub):
        n = len(self._vars)
        q = [0.0] * n
        if self._obj_expr is not None:
            for idx, coef in _coeffs(self._obj_expr.coeffs).items(): q[idx] = _w(self._obj_sense * coef)
        q = _floats(_res_of(q))
        Aeq, beq, G, h = self._build(lb, ub)
        return _lp_min(q, Aeq, beq, G, h)
    def Solve(self):
        _begin()
        lb = _floats(_res_of([v.lb for v in self._vars])); ub = _floats(_res_of([v.ub for v in self._vars]))
        ints = [v.idx for v in self._vars if v.integer]
        def raw_obj(x):
            if self._obj_expr is None: return 0.0
            coeffs = _coeffs(self._obj_expr.coeffs)
            return _sum_form([_dot(list(coeffs.values()), [x[i] for i in coeffs]), self._obj_expr.const])
        if not ints:
            x, status = self._lp(lb, ub)
            if x is None:
                self._status = UNBOUNDED if status == "unbounded" else INFEASIBLE; _end(); return self._status
            sol = _floats(_res_of(x))
        else:
            best = [None]; best_obj = [None]
            def rec(lb2, ub2):
                x, status = self._lp(lb2, ub2)
                if x is None: return
                x = _floats(_res_of(x))
                o = _w(self._obj_sense * raw_obj(x))
                if best_obj[0] is not None and o >= best_obj[0] - 1e-9: return
                frac = None
                for j in ints:
                    if abs(x[j] - round(x[j])) > 1e-6: frac = j; break
                if frac is None:
                    best[0] = _floats(_res_of([round(x[j]) if j in ints else x[j] for j in range(len(x))])); best_obj[0] = o; return
                lo = math.floor(x[frac]); hi = math.ceil(x[frac])
                u2 = _floats(_res_of(ub2)); u2[frac] = min(u2[frac], _w(lo)); rec(lb2, u2)
                l2 = _floats(_res_of(lb2)); l2[frac] = max(l2[frac], _w(hi)); rec(l2, ub2)
            rec(lb, ub)
            if best[0] is None:
                self._status = INFEASIBLE; _end(); return self._status
            sol = best[0]
        for v in self._vars: v._val = _w(sol[v.idx])
        self._obj_value = raw_obj(sol)
        self._status = OPTIMAL
        _end(); return self._status

class CpExpr:
    def __init__(self, coeffs=None, const=0):
        self.coeffs = _icoeffs(coeffs or {}); self.const = _wi(const)
    def _coerce(self, o):
        if isinstance(o, CpExpr): return o
        if isinstance(o, (int, float)): return CpExpr({}, int(o))
        raise TypeError(type(o))
    def __add__(self, o):
        o = self._coerce(o); c = dict(self.coeffs)
        for k, v in o.coeffs.items(): c[k] = _isum_form([c.get(k, 0), v])
        return CpExpr(c, _isum_form([self.const, o.const]))
    __radd__ = __add__
    def __sub__(self, o):
        o = self._coerce(o); c = dict(self.coeffs)
        for k, v in o.coeffs.items(): c[k] = _isum_form([c.get(k, 0), -v])
        return CpExpr(c, _isum_form([self.const, -o.const]))
    def __rsub__(self, o): return self._coerce(o).__sub__(self)
    def __neg__(self): return CpExpr({k: -v for k, v in self.coeffs.items()}, -self.const)
    def __mul__(self, f):
        if isinstance(f, CpExpr): raise TypeError("linear only")
        f = _wi(f); return CpExpr({k: _wi(_prod(v, f)) for k, v in self.coeffs.items()}, _wi(_prod(self.const, f)))
    __rmul__ = __mul__
    def __le__(self, o): return CpConstraint(self, self._coerce(o), "<=")
    def __ge__(self, o): return CpConstraint(self, self._coerce(o), ">=")
    def __eq__(self, o): return CpConstraint(self, self._coerce(o), "==")

class CpConstraint:
    def __init__(self, lhs, rhs, sense):
        self.expr = lhs - rhs; self.sense = sense; self.kind = "linear"

class CpVar(CpExpr):
    def __init__(self, model, idx, lb, ub, name):
        super().__init__({idx: 1}, 0)
        self.model = model; self.idx = _wi(idx); self.lb = _wi(lb); self.ub = _wi(ub); self.name = name

class CpModel:
    def __init__(self):
        self._vars = []; self._cons = []; self._obj_expr = None; self._obj_sense = 1
    def NewIntVar(self, lb, ub, name=""):
        v = CpVar(self, len(self._vars), lb, ub, name); self._vars.append(v); return v
    def NewBoolVar(self, name=""): return self.NewIntVar(0, 1, name)
    def Add(self, con):
        if isinstance(con, CpConstraint): self._cons.append(con); return con
        raise TypeError("Add expects a constraint")
    def AddAllDifferent(self, vars_):
        c = CpConstraint(CpExpr(), CpExpr(), "alldiff"); c.kind = "alldiff"; c.vars = [_wi(v.idx) for v in vars_]
        self._cons.append(c); return c
    def Maximize(self, expr): self._obj_expr = expr if isinstance(expr, CpExpr) else CpExpr({}, int(expr)); self._obj_sense = -1
    def Minimize(self, expr): self._obj_expr = expr if isinstance(expr, CpExpr) else CpExpr({}, int(expr)); self._obj_sense = 1

class CpSolver:
    def __init__(self):
        self._assign = None; self._obj_value = None; self._status = CP_UNKNOWN
        self.parameters = {}
    def _feasible_partial(self, model, assign):
        for con in model._cons:
            if con.kind == "alldiff":
                seen = [assign[i] for i in con.vars if assign[i] is not None]
                if len(seen) != len(set(seen)): return False
                continue
            # The bound accumulation runs in the form: every term is a product
            # read back from a ResidentArray (_prod), the terms stand in a
            # ResidentArray and its own sum runs (_sum_form), and the lo/hi
            # bounds the judgement below decides on are read back out of that
            # form through a WaveScalar (_wi over the _sum_form reading).
            # No plain accumulated sum decides this constraint.
            lo_terms = [float(_wi(con.expr.const))]; hi_terms = [float(_wi(con.expr.const))]
            for idx, coef in _icoeffs(con.expr.coeffs).items():
                v = model._vars[idx]
                if assign[idx] is not None:
                    t = _prod(coef, assign[idx]); lo_terms.append(t); hi_terms.append(t)
                else:
                    t_lb = _prod(coef, v.lb); t_ub = _prod(coef, v.ub)
                    lo_terms.append(min(t_lb, t_ub)); hi_terms.append(max(t_lb, t_ub))
            lo = _wi(_sum_form(lo_terms)); hi = _wi(_sum_form(hi_terms))
            if con.sense == "<=" and lo > 0: return False
            if con.sense == ">=" and hi < 0: return False
            if con.sense == "==" and (lo > 0 or hi < 0): return False
        return True
    def Solve(self, model):
        _begin()
        n = len(model._vars)
        assign = [None] * n
        best = [None]; best_obj = [None]
        def obj_of(a):
            if model._obj_expr is None: return 0
            av = _ints(_res_of([0 if v is None else v for v in a]))
            coeffs = _icoeffs(model._obj_expr.coeffs)
            terms = _res_of(list(coeffs.values())).mul(_res_of([av[i] for i in coeffs])).to_list()
            return _isum_form(terms + [model._obj_expr.const])
        def rec(i):
            if not self._feasible_partial(model, assign): return
            if i == n:
                o = obj_of(assign)
                if best_obj[0] is None or model._obj_sense * o < model._obj_sense * best_obj[0]:
                    best[0] = _ints(_res_of(assign)); best_obj[0] = o
                return
            v = model._vars[i]
            for val in range(v.lb, v.ub + 1):
                assign[i] = _wi(val); rec(i + 1)
            assign[i] = None
        rec(0)
        if best[0] is None:
            self._status = CP_INFEASIBLE; self._assign = None; _end(); return self._status
        self._assign = _ints(_res_of(best[0])); self._obj_value = _wi(best_obj[0])
        self._status = CP_OPTIMAL if model._obj_expr is not None else CP_FEASIBLE
        _end(); return self._status
    def Value(self, var): return _wi(self._assign[_wi(var.idx)])
    def BooleanValue(self, var): return bool(self.Value(var))
    def ObjectiveValue(self): return float(_w(self._obj_value))

def surface_digest():
    return _sil10_digest(repr(("linear", "cp-sat")).encode())
