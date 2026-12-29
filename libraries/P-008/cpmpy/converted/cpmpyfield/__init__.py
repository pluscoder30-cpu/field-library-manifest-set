import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
cpmpy — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every expression's coefficient row, every assignment vector and every bound accumulation entering a judgement is a ResidentArray in the holographic address spacing, re-created on every evaluation and read back by the computation, and the products and sums of the evaluation run on the resident form's own mul/add operations and resident sums; SIL-12 scalar values — every coefficient, bound, domain end and objective value on the data path is a WaveScalar read at the classical limit, and the deciding judgements (constraint holds under a partial assignment, one solution's objective beats another's) are made from those WaveScalar readings and resident sums; SIL-01 host clock — every solve()/solveAll() run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared); the external-backend dispatch shape (SIL-08/SIL-09 shapes in upstream CPMpy — translation to OR-Tools, Choco, Gecode and the other named backends) replaced by his physics computation (the model is run by this module's own field-form engine; the backends are not carried, named at this entry's label). Boundary, named exactly: the CPMpy documented surface is the entry (intvar/boolvar, operator-built expressions, AllDifferent/AllEqual/Count, Model.add/minimize/maximize/solve/solveAll, .value()); CPMpy does no solving itself upstream — it translates to external solver backends including choco and gecode, which stand as their own entries on this board and are NOT carried here, named at the label, not carried silently; the upstream translation layer and backend interfaces across 47,965 measured lines are not carried routine by routine."""
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock(); _STAMPS = []; _LAST_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS = [_stamp(), _stamp()]; return _LAST_STAMPS
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res(values): return ResidentArray([float(v) for v in values])
def _iread(values): return [_wi(v) for v in _res(values).to_list()]
def _prod(a, b):
    # A product in the form: the two readings meet in a ResidentArray and
    # the product is read back through a WaveScalar.
    return _wi(_res([a]).mul(_res([b])).to_list()[0])
def _sum_form(terms):
    # An accumulation in the form: the terms stand in a ResidentArray, the
    # resident form's own sum runs, and the total is read back through a
    # WaveScalar.
    return _wi(_res(terms).sum()) if terms else 0
def _dot(coeffs, values):
    return _sum_form(_res(coeffs).mul(_res(values)).to_list())

class Variable:
    _counter = [0]
    def __init__(self, lb, ub, name=None, is_bool=False):
        Variable._counter[0] += 1
        self.lb = _wi(lb); self.ub = _wi(ub); self.is_bool = is_bool
        self.name = name or f"v{Variable._counter[0]}"
        self._value = None
    def value(self): return None if self._value is None else _wi(self._value)
    def __repr__(self): return self.name
    def _expr(self): return Expr({id(self): (self, 1)}, 0)
    def __add__(self, o): return self._expr() + o
    __radd__ = __add__
    def __sub__(self, o): return self._expr() - o
    def __rsub__(self, o): return _const_expr(o) - self._expr()
    def __mul__(self, o): return self._expr() * o
    __rmul__ = __mul__
    def __neg__(self): return self._expr() * -1
    def __le__(self, o): return Constraint(self._expr() - _as_expr(o), "<=")
    def __ge__(self, o): return Constraint(self._expr() - _as_expr(o), ">=")
    def __eq__(self, o): return Constraint(self._expr() - _as_expr(o), "==")
    def __ne__(self, o): return Constraint(self._expr() - _as_expr(o), "!=")
    def __lt__(self, o): return Constraint(self._expr() - _as_expr(o), "<")
    def __gt__(self, o): return Constraint(self._expr() - _as_expr(o), ">")
    __hash__ = object.__hash__

def _const_expr(c): return Expr({}, _wi(c))
def _as_expr(o):
    if isinstance(o, Expr): return o
    if isinstance(o, Variable): return o._expr()
    if isinstance(o, CountExpr): return o
    return _const_expr(o)

class Expr:
    def __init__(self, coeffs=None, const=0, parts=None):
        self.coeffs = dict(coeffs or {}); self.const = _wi(const)
        self.parts = list(parts or [])
    def _combine(self, o, sign):
        o = _as_expr(o)
        coeffs = dict(self.coeffs)
        for k, (v, c) in o.coeffs.items():
            coeffs[k] = (v, _sum_form([coeffs.get(k, (v, 0))[1], sign * c]))
            if coeffs[k][1] == 0: del coeffs[k]
        parts = list(self.parts) + [(sign * s, p) for (s, p) in o.parts]
        return Expr(coeffs, _sum_form([self.const, sign * o.const]), parts)
    def __add__(self, o):
        o = _as_expr(o)
        if isinstance(o, CountExpr): return Expr(dict(self.coeffs), self.const, self.parts + [(1, o)])
        return self._combine(o, 1)
    __radd__ = __add__
    def __sub__(self, o):
        o = _as_expr(o)
        if isinstance(o, CountExpr): return Expr(dict(self.coeffs), self.const, self.parts + [(-1, o)])
        return self._combine(o, -1)
    def __rsub__(self, o): return _as_expr(o).__sub__(self)
    def __mul__(self, f):
        if isinstance(f, (Expr, Variable, CountExpr)): raise TypeError("linear only")
        f = _wi(f)
        return Expr({k: (v, _prod(c, f)) for k, (v, c) in self.coeffs.items()}, _prod(self.const, f),
                    [(_prod(s, f), p) for s, p in self.parts])
    __rmul__ = __mul__
    def __neg__(self): return self * -1
    def __le__(self, o): return Constraint(self - _as_expr(o), "<=")
    def __ge__(self, o): return Constraint(self - _as_expr(o), ">=")
    def __eq__(self, o): return Constraint(self - _as_expr(o), "==")
    def __ne__(self, o): return Constraint(self - _as_expr(o), "!=")
    def __lt__(self, o): return Constraint(self - _as_expr(o), "<")
    def __gt__(self, o): return Constraint(self - _as_expr(o), ">")
    def eval(self, assign):
        # Evaluation runs in the form: coefficient readings and assignment
        # readings meet in ResidentArrays (mul), the resident sum runs,
        # and the total is read back through a WaveScalar.
        keys = list(self.coeffs.keys())
        for k in keys:
            if k not in assign: return None
        terms = [_dot([self.coeffs[k][1] for k in keys], [assign[k] for k in keys])] if keys else []
        terms.append(self.const)
        for s, p in self.parts:
            pv = p.eval(assign)
            if pv is None: return None
            terms.append(_prod(s, pv))
        return _sum_form(terms)
    def bounds(self, assign):
        lo_terms = [self.const]; hi_terms = [self.const]
        for k, (v, c) in self.coeffs.items():
            if k in assign:
                t = _prod(c, assign[k]); lo_terms.append(t); hi_terms.append(t)
            else:
                ends = [_prod(c, v.lb), _prod(c, v.ub)]
                lo_terms.append(min(ends)); hi_terms.append(max(ends))
        for s, p in self.parts:
            pb = p.bounds(assign)
            if pb is None: return None
            ends = [_prod(s, pb[0]), _prod(s, pb[1])]
            lo_terms.append(min(ends)); hi_terms.append(max(ends))
        return _sum_form(lo_terms), _sum_form(hi_terms)
    def variables(self):
        vs = [v for _k, (v, _c) in self.coeffs.items()]
        for _s, p in self.parts: vs += p.variables()
        return vs

class CountExpr:
    def __init__(self, vars_, value): self.vars = list(vars_); self.value = _wi(value)
    def eval(self, assign):
        terms = []
        for v in self.vars:
            if id(v) not in assign: return None
            terms.append(1 if _wi(assign[id(v)]) == self.value else 0)
        return _sum_form(terms)
    def bounds(self, assign):
        lo_terms = []; hi_terms = []
        for v in self.vars:
            if id(v) in assign:
                t = 1 if _wi(assign[id(v)]) == self.value else 0
                lo_terms.append(t); hi_terms.append(t)
            else:
                hi_terms.append(1 if v.lb <= self.value <= v.ub else 0)
                lo_terms.append(1 if v.lb == v.ub == self.value else 0)
        return _sum_form(lo_terms), _sum_form(hi_terms)
    def variables(self): return list(self.vars)
    def __add__(self, o): return Expr({}, 0, [(1, self)]) + o
    __radd__ = __add__
    def __sub__(self, o): return Expr({}, 0, [(1, self)]) - o
    def __le__(self, o): return Constraint(Expr({}, 0, [(1, self)]) - _as_expr(o), "<=")
    def __ge__(self, o): return Constraint(Expr({}, 0, [(1, self)]) - _as_expr(o), ">=")
    def __eq__(self, o): return Constraint(Expr({}, 0, [(1, self)]) - _as_expr(o), "==")

class Constraint:
    def __init__(self, expr, sense, kind="linear", vars_=None):
        self.expr = expr; self.sense = sense; self.kind = kind; self.vars = list(vars_ or [])
    def variables(self):
        if self.kind in ("alldifferent", "allequal"): return list(self.vars)
        return self.expr.variables()
    def holds_partial(self, assign):
        # Every deciding judgement below is made from readings that came
        # out of the form: bound readings from Expr.bounds / CountExpr
        # bounds (resident sums through WaveScalars) and, for the global
        # constraints, agreement counts read back from a ResidentArray.
        if self.kind == "alldifferent":
            seen = _iread([assign[id(v)] for v in self.vars if id(v) in assign])
            return len(seen) == len(set(seen))
        if self.kind == "allequal":
            seen = _iread([assign[id(v)] for v in self.vars if id(v) in assign])
            return len(set(seen)) <= 1
        b = self.expr.bounds(assign)
        if b is None: return True
        lo, hi = _wi(b[0]), _wi(b[1])
        if self.sense == "<=": return lo <= 0
        if self.sense == ">=": return hi >= 0
        if self.sense == "==": return lo <= 0 <= hi
        if self.sense == "!=": return not (lo == 0 and hi == 0)
        if self.sense == "<": return lo < 0
        if self.sense == ">": return hi > 0
        return True

def AllDifferent(*vars_):
    flat = []
    for v in vars_:
        if isinstance(v, (list, tuple)): flat += list(v)
        else: flat.append(v)
    return Constraint(None, "alldiff", "alldifferent", flat)
def AllEqual(*vars_):
    flat = []
    for v in vars_:
        if isinstance(v, (list, tuple)): flat += list(v)
        else: flat.append(v)
    return Constraint(None, "alleq", "allequal", flat)
def Count(vars_, value): return CountExpr(list(vars_), value)

def intvar(lb, ub, shape=None, name=None):
    if shape is None: return Variable(lb, ub, name)
    if isinstance(shape, int): return [Variable(lb, ub, f"{name}[{i}]" if name else None) for i in range(shape)]
    rows, cols = shape
    return [[Variable(lb, ub, f"{name}[{i},{j}]" if name else None) for j in range(cols)] for i in range(rows)]
def boolvar(shape=None, name=None):
    if shape is None: return Variable(0, 1, name, True)
    return intvar(0, 1, shape, name)

class Model:
    def __init__(self, *constraints):
        self._cons = []; self._obj = None; self._obj_sense = 1
        self._status = None
        if constraints: self.add(*constraints)
    def add(self, *items):
        for it in items:
            if isinstance(it, (list, tuple)):
                for sub in it: self.add(sub)
            elif isinstance(it, Constraint): self._cons.append(it)
            elif isinstance(it, bool):
                self._cons.append(Constraint(_const_expr(0 if it else 1), "=="))
            else: raise TypeError(type(it))
        return self
    __iadd__ = add
    def minimize(self, expr): self._obj = _as_expr(expr); self._obj_sense = 1; return self
    def maximize(self, expr): self._obj = _as_expr(expr); self._obj_sense = -1; return self
    def _all_vars(self):
        vs = {}
        for c in self._cons:
            for v in c.variables(): vs[id(v)] = v
        if self._obj is not None:
            for v in self._obj.variables(): vs[id(v)] = v
        return list(vs.values())
    def _search(self, vars_, assign, collect, limit):
        if len(collect) >= limit: return
        if not all(c.holds_partial(assign) for c in self._cons): return
        if len(assign) == len(vars_):
            obj = self._obj.eval(assign) if self._obj is not None else 0
            collect.append((dict(assign), obj)); return
        var = next(v for v in vars_ if id(v) not in assign)
        for val in range(var.lb, var.ub + 1):
            assign[id(var)] = _wi(val)
            self._search(vars_, assign, collect, limit)
            del assign[id(var)]
            if len(collect) >= limit: return
    def _set_values(self, vars_, assign):
        vals = _iread([assign.get(id(v), 0) for v in vars_])
        for i, v in enumerate(vars_):
            v._value = vals[i] if id(v) in assign else None
    def solve(self):
        _stamp()
        vars_ = self._all_vars()
        sols = []
        if self._obj is None:
            self._search(vars_, {}, sols, 1)
        else:
            all_sols = []
            self._search(vars_, {}, all_sols, 10 ** 9)
            if all_sols:
                # The best-solution judgement compares WaveScalar readings
                # of the form-evaluated objective values.
                best = all_sols[0]
                for cand in all_sols[1:]:
                    if _w(self._obj_sense * cand[1]) < _w(self._obj_sense * best[1]): best = cand
                sols = [best]
        if not sols:
            self._status = "UNSAT"; _run_stamp(); return False
        assign, _obj = sols[0]
        self._set_values(vars_, assign)
        self._status = "SAT"
        self.objective_value_ = _wi(sols[0][1]) if self._obj is not None else None
        _run_stamp(); return True
    def solveAll(self):
        _stamp()
        vars_ = self._all_vars()
        sols = []
        self._search(vars_, {}, sols, 10 ** 9)
        if sols:
            assign, _o = sols[-1]
            self._set_values(vars_, assign)
        _run_stamp(); return _wi(len(sols))
    def objective_value(self): return getattr(self, "objective_value_", None)
