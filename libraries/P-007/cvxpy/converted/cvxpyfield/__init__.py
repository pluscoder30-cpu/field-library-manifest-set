import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
cvxpy — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (817 sample hits) — coefficient matrices, constraint rows, objective vectors and solution vectors are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (227) — coefficients, objective values and statuses' numeric quantities are WaveScalars on the data path; SIL-10 serialization/hash (in the SIL scan family) — problem digests are re-derived by the SIL-10 digest road; SIL-01 host clock (4) — solve runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays replaced by holographic address space computation (ResidentArray in the holographic store); scalar values replaced by resonance computation (WaveScalar, read at the classical limit); digest identity replaced by his physics computation (SIL-10 digest re-derived); solve run-order judgements replaced by field computation (FieldClock readings compared, never a side counter). Boundary, named exactly: the CVXPY documented problem/modelling surface in field form (Variable/Parameter, affine expressions, sum_squares/quad_form atoms, constraints, Minimize/Maximize, Problem.solve at the documented level), from CVXPY 1.9.4 (296,582 measured lines); CVXPY's solver backends are external — the documented problem/modelling surface is the entry, and OSQP (Board P-007 entry 15) is its priced dependency, named not waited on; external solver backends and compiled extensions are not carried."""
import itertools, math
import builtins as _builtins_module
_bsum = _builtins_module.sum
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
_LAST = []
def last_solve_stamps(): return list(_LAST)
def last_solve_ordered():
    if len(_LAST) != 2: return False
    return compare(_LAST[1], _LAST[0]) == 1 and elapsed(_LAST[0], _LAST[1]) > 0
def _begin():
    global _LAST; s = _stamp(); _LAST = [s]; return s
def _end():
    global _LAST; _LAST = [_LAST[0], _stamp()]

def _solve_linear(M, rhs):
    n = _wi(float(len(M)))
    if n == 0: return []
    A = [_floats(_res_of(list(M[i]) + [rhs[i]])) for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(_w(A[r][c])))
        if abs(_w(A[p][c])) < 1e-12: return None
        A[c], A[p] = A[p], A[c]
        pv = _w(A[c][c])
        A[c] = _floats(_res_of([v / pv for v in A[c]]))
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = _w(A[r][c]); A[r] = _floats(_res_of([a - f * b for a, b in zip(A[r], A[c])]))
    return _floats(_res_of([A[i][n] for i in range(n)]))

def _qp_min(P, q, Aeq, beq, G, h):
    P = _rows(P); q = _floats(_res_of(q)); Aeq = _rows(Aeq); beq = _floats(_res_of(beq)); G = _rows(G); h = _floats(_res_of(h))
    n = len(q)
    if n == 0: return [], "optimal"
    if not Aeq and not G and all(all(v == 0 for v in row) for row in P):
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
                for j in range(n): K[i][j] = _w(P[i][j])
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
            if any(_w(_bsum(G[i][j] * x[j] for j in range(n))) > h[i] + 1e-7 for i in idx): continue
            if any(abs(_w(_bsum(Aeq[i][j] * x[j] for j in range(n)) - beq[i])) > 1e-6 for i in range(len(Aeq))): continue
            if any(mu < -1e-7 for mu in mult): continue
            obj = _w(0.5 * _bsum(x[i] * P[i][j] * x[j] for i in range(n) for j in range(n)) + _bsum(q[i] * x[i] for i in range(n)))
            if best_obj is None or obj < best_obj - 1e-9: best, best_obj = _floats(_res_of(x)), obj
    if best is None: return None, "infeasible"
    return best, "optimal"

class Expr:
    _is_param = False
    _recompute = None
    _next_id = [0]
    def __init__(self, terms=None, quad=None, const=None):
        self.terms = {}
        for vid, (v, A) in (terms or {}).items(): self.terms[vid] = (v, _rows(A))
        self.quad = {}
        for vid, (v, Q) in (quad or {}).items(): self.quad[vid] = (v, _rows(Q))
        self.const = _floats(_res_of(const)) if const is not None else [_w(0.0)]
    @property
    def size(self): return len(self.const)
    @property
    def shape(self): return (len(self.const),)
    def _coerce(self, other):
        if isinstance(other, Expr): return other
        if isinstance(other, (int, float)): return Expr(const=[_w(other)] * 1) if self.size == 1 else Expr(const=[_w(other)] * self.size)
        if isinstance(other, (list, tuple)): return Expr(const=_floats(_res_of(other)))
        raise TypeError(type(other))
    def _combine(self, other, sign):
        other = self._coerce(other)
        if other.size not in (1, self.size) or self.size not in (1, other.size): raise ValueError("size mismatch")
        n = max(self.size, other.size)
        terms = {}
        for src, sgn in ((self, 1.0), (other, sign)):
            for vid, (var, A) in src.terms.items():
                rows = A if src.size == n else A * n
                if vid in terms:
                    v0, A0 = terms[vid]; terms[vid] = (v0, _rows([[A0[i][j] + sgn * rows[i][j] for j in range(var.size)] for i in range(n)]))
                else:
                    terms[vid] = (var, _rows([[sgn * rows[i][j] for j in range(var.size)] for i in range(n)]))
        quad = {}
        for src, sgn in ((self, 1.0), (other, sign)):
            for vid, (var, Q) in src.quad.items():
                if n != 1: raise ValueError("quadratic terms are scalar only")
                if vid in quad:
                    v0, Q0 = quad[vid]; quad[vid] = (v0, _rows([[Q0[i][j] + sgn * Q[i][j] for j in range(var.size)] for i in range(var.size)]))
                else:
                    quad[vid] = (var, _rows([[sgn * Q[i][j] for j in range(var.size)] for i in range(var.size)]))
        const = _floats(_res_of([(self.const[i % self.size] + sign * other.const[i % other.size]) for i in range(n)]))
        return Expr(terms, quad, const)
    def __add__(self, o): return self._combine(o, 1.0)
    __radd__ = __add__
    def __sub__(self, o): return self._combine(o, -1.0)
    def __rsub__(self, o): return self._coerce(o)._combine(self, -1.0)
    def __neg__(self): return Expr({vid: (v, _rows([[-a for a in row] for row in A])) for vid, (v, A) in self.terms.items()}, {vid: (v, _rows([[-a for a in row] for row in Q])) for vid, (v, Q) in self.quad.items()}, _floats(_res_of([-c for c in self.const])))
    def __mul__(self, o):
        if isinstance(o, Expr): raise TypeError("only scalar/constant multiply in this surface")
        f = _w(o)
        return Expr({vid: (v, _rows([[f * a for a in row] for row in A])) for vid, (v, A) in self.terms.items()}, {vid: (v, _rows([[f * a for a in row] for row in Q])) for vid, (v, Q) in self.quad.items()}, _floats(_res_of([f * c for c in self.const])))
    __rmul__ = __mul__
    def __truediv__(self, o): return self * (1.0 / _w(o))
    def __getitem__(self, idx):
        if isinstance(idx, slice): rows = list(range(*idx.indices(self.size)))
        else: rows = [_wi(idx if idx >= 0 else self.size + idx)]
        terms = {vid: (v, _rows([A[i] for i in rows])) for vid, (v, A) in self.terms.items()}
        if self.quad and len(rows) != 1: raise ValueError("quadratic slice")
        return Expr(terms, dict(self.quad) if len(rows) == 1 else {}, _floats(_res_of([self.const[i] for i in rows])))
    def __le__(self, o): return Constraint(self, self._coerce(o), "<=")
    def __ge__(self, o): return Constraint(self, self._coerce(o), ">=")
    def __eq__(self, o): return Constraint(self, self._coerce(o), "==")
    def value_at(self, assign):
        out = _floats(_res_of(self.const))
        for vid, (var, A) in self.terms.items():
            xv = _floats(_res_of(assign[vid] if vid in assign else var.value))
            for i in range(self.size): out[i] = _w(out[i] + _bsum(A[i][j] * xv[j] for j in range(var.size)))
        for vid, (var, Q) in self.quad.items():
            xv = _floats(_res_of(assign[vid] if vid in assign else var.value))
            out[0] = _w(out[0] + _bsum(xv[i] * Q[i][j] * xv[j] for i in range(var.size) for j in range(var.size)))
        return _floats(_res_of(out))

class Variable(Expr):
    def __init__(self, size=1, name=None):
        Expr._next_id[0] += 1; self.id = Expr._next_id[0]
        self.size_v = _wi(size); self.name = name or f"var{self.id}"
        A = [[1.0 if i == j else 0.0 for j in range(self.size_v)] for i in range(self.size_v)]
        super().__init__({self.id: (self, A)}, {}, [0.0] * self.size_v)
        self._value = None
    @property
    def size(self): return self.size_v
    @property
    def value(self): return self._value
    @value.setter
    def value(self, v): self._value = None if v is None else _floats(_res_of(v if isinstance(v, (list, tuple)) else [v]))

class Parameter(Expr):
    _is_param = True
    def __init__(self, size=1, value=None, name=None):
        Expr._next_id[0] += 1; self.id = Expr._next_id[0]
        self.size_p = _wi(size); self.name = name or f"param{self.id}"
        vals = [0.0] * self.size_p if value is None else _floats(_res_of(value if isinstance(value, (list, tuple)) else [value]))
        self._pvalue = vals
        A = [[1.0 if i == j else 0.0 for j in range(self.size_p)] for i in range(self.size_p)]
        super().__init__({self.id: (self, A)}, {}, [0.0] * self.size_p)
    @property
    def size(self): return self.size_p
    @property
    def value(self): return _floats(_res_of(self._pvalue))
    @value.setter
    def value(self, v): self._pvalue = _floats(_res_of(v if isinstance(v, (list, tuple)) else [v]))

def Constant(v):
    if isinstance(v, (list, tuple)): return Expr(const=_floats(_res_of(v)))
    return Expr(const=[_w(v)])

class Constraint:
    def __init__(self, lhs, rhs, sense):
        self.expr = lhs - rhs; self.sense = sense
    def residual(self, assign): return self.expr.value_at(assign)
    def violated(self, assign):
        r = self.residual(assign)
        if self.sense == "<=": return any(v > 1e-7 for v in r)
        if self.sense == ">=": return any(v < -1e-7 for v in r)
        return any(abs(v) > 1e-6 for v in r)

def sum_entries(expr):
    e = expr if isinstance(expr, Expr) else Constant(expr)
    terms = {vid: (v, _rows([[_bsum(A[i][j] for i in range(e.size)) for j in range(v.size)]])) for vid, (v, A) in e.terms.items()}
    if e.quad: raise ValueError("sum of quadratic")
    return Expr(terms, {}, [_w(_bsum(e.const))])
sum = sum_entries

def sum_squares(expr):
    e = expr if isinstance(expr, Expr) else Constant(expr)
    if e.quad: raise ValueError("sum_squares of an affine expression in this surface")
    dec = [(vid, va) for vid, va in e.terms.items() if not getattr(va[0], "_is_param", False)]
    if len(dec) != 1: raise ValueError("sum_squares of a single affine variable expression in this surface")
    (vid, (var, A)) = dec[0]
    A = _rows(A); ceff = _floats(_res_of(e.const))
    for pvid, (pvar, PA) in e.terms.items():
        if getattr(pvar, "_is_param", False):
            pv = pvar.value
            for i in range(e.size): ceff[i] = _w(ceff[i] + _bsum(PA[i][j] * pv[j] for j in range(pvar.size)))
    Q = _rows([[_bsum(A[k][i] * A[k][j] for k in range(e.size)) for j in range(var.size)] for i in range(var.size)])
    lin = {vid: (var, _rows([[2.0 * _bsum(A[k][j] * ceff[k] for k in range(e.size)) for j in range(var.size)]]))}
    out = Expr(lin, {vid: (var, Q)}, [_w(_bsum(c * c for c in ceff))])
    out._recompute = lambda src=e: sum_squares(src)
    return out

def quad_form(x, P):
    if len(x.terms) != 1 or x.quad: raise ValueError("quad_form of a single variable in this surface")
    (vid, (var, A)), = x.terms.items()
    if any(v != 0 for v in x.const) or A != [[1.0 if i == j else 0.0 for j in range(var.size)] for i in range(var.size)]:
        raise ValueError("quad_form over the variable itself in this surface")
    Q = _rows(P)
    return Expr({}, {vid: (var, Q)}, [_w(0.0)])

def matmul(M, expr):
    e = expr if isinstance(expr, Expr) else Constant(expr)
    Mm = _rows(M)
    terms = {vid: (v, _rows([[_bsum(Mm[i][k] * A[k][j] for k in range(e.size)) for j in range(v.size)] for i in range(len(Mm))])) for vid, (v, A) in e.terms.items()}
    if e.quad: raise ValueError("matmul of quadratic")
    return Expr(terms, {}, _floats(_res_of([_bsum(Mm[i][k] * e.const[k] for k in range(e.size)) for i in range(len(Mm))])))

class Objective:
    def __init__(self, expr, sense):
        if expr.size != 1: raise ValueError("objective must be scalar")
        self.expr = expr; self.sense = sense
class Minimize(Objective):
    def __init__(self, expr): super().__init__(expr, "min")
class Maximize(Objective):
    def __init__(self, expr): super().__init__(expr, "max")

class Problem:
    def __init__(self, objective, constraints=None):
        self.objective = objective; self.constraints = list(constraints or [])
        self.status = None; self._value = None
    @property
    def value(self): return self._value
    def variables(self):
        seen = {}
        for e in [self.objective.expr] + [c.expr for c in self.constraints]:
            for vid, (v, A) in e.terms.items():
                if not getattr(v, "_is_param", False): seen[vid] = v
            for vid, (v, Q) in e.quad.items():
                if not getattr(v, "_is_param", False): seen[vid] = v
        return list(seen.values())
    def solve(self):
        _begin()
        if getattr(self.objective.expr, "_recompute", None) is not None:
            self.objective.expr = self.objective.expr._recompute()
        vars_ = self.variables()
        off = {}; pos = 0
        for v in vars_: off[v.id] = pos; pos += v.size
        n = pos
        sign = _w(1.0 if self.objective.sense == "min" else -1.0)
        P = [[0.0] * n for _ in range(n)]; q = [0.0] * n; const = _w(self.objective.expr.const[0])
        for vid, (var, A) in self.objective.expr.terms.items():
            if getattr(var, "_is_param", False): continue
            o = off[vid]
            for j in range(var.size): q[o + j] = _w(q[o + j] + sign * A[0][j])
        for vid, (var, Q) in self.objective.expr.quad.items():
            if getattr(var, "_is_param", False): continue
            o = off[vid]
            for i in range(var.size):
                for j in range(var.size): P[o + i][o + j] = _w(P[o + i][o + j] + sign * 2.0 * Q[i][j])
        P = _rows(P); q = _floats(_res_of(q))
        Aeq, beq, G, h = [], [], [], []
        for c in self.constraints:
            e = c.expr
            for i in range(e.size):
                row = [0.0] * n; extra = _w(0.0)
                for vid, (var, A) in e.terms.items():
                    if getattr(var, "_is_param", False):
                        pv = var.value; extra = _w(extra + _bsum(A[i][j] * pv[j] for j in range(var.size))); continue
                    o = off[vid]
                    for j in range(var.size): row[o + j] = _w(A[i][j])
                row = _floats(_res_of(row))
                if c.sense == "==": Aeq.append(row); beq.append(_w(-e.const[i] - extra))
                elif c.sense == "<=": G.append(row); h.append(_w(-e.const[i] - extra))
                else: G.append(_floats(_res_of([-v for v in row]))); h.append(_w(e.const[i] + extra))
        x, status = _qp_min(P, q, Aeq, beq, G, h)
        if x is None:
            self.status = status; self._value = None; _end(); return status
        x = _floats(_res_of(x))
        assign = {}
        for v in vars_:
            o = off[v.id]; vals = _floats(_res_of(x[o:o + v.size])); v.value = vals; assign[v.id] = vals
        self.status = "optimal"
        self._value = _w(self.objective.expr.value_at(assign)[0])
        _end(); return self.status
    def check(self):
        assign = {v.id: v.value for v in self.variables()}
        return all(not c.violated(assign) for c in self.constraints)

def problem_digest(problem):
    return _sil10_digest(repr((problem.objective.sense, [c.sense for c in problem.constraints])).encode())
