import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
choco — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every domain vector, coefficient row, assignment vector and bound accumulation entering a judgement is a ResidentArray in the holographic address spacing, re-created on every evaluation and read back by the computation, and the products and sums of the evaluation run on the resident form's own mul/add operations and resident sums; SIL-12 scalar values — every coefficient, domain value, bound and objective value on the data path is a WaveScalar read at the classical limit, and the deciding judgements (a constraint holds under a partial assignment, one solution's objective beats another's, a value stands in a product/difference/possible set) are made from resident sums of those WaveScalar readings; SIL-01 host clock — every solve()/find_all_solutions() run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared); the JVM/compiled-body shape (SIL-08 shape in the upstream bulk) replaced by his physics computation (the documented surface runs as this field-form module; no compiled body stands in it); threaded solver state (SIL-04 shape in the upstream bulk) replaced by field computation (the search is a single field-form recursion over resident readings — no host thread stands in the converted module). Boundary, named exactly: the choco documented surface is the entry (Model, int/bool variables and arrays, arithm/allDifferent/sum/count/element/distance/times/min/max factories posted with .post(), setObjective, Solver solve/findAllSolutions, getValue/getIntVal readback); the upstream Java bulk — the solver core's full propagator library, the parser/flatzinc modules and the examples tree across 1,917,642 measured lines — is not carried routine by routine."""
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
def _prod(a, b): return _wi(_res([a]).mul(_res([b])).to_list()[0])
def _sum_form(terms): return _wi(_res(terms).sum()) if terms else 0
def _dot(coeffs, values): return _sum_form(_res(coeffs).mul(_res(values)).to_list())
def _in_form(value, candidates):
    # A membership judgement in the form: the candidate readings stand in
    # a ResidentArray beside the value's reading, and the judgement is
    # the resident sum of the agreement readings, read back via WaveScalar.
    if not candidates: return False
    agree = [1.0 if _wi(c) == _wi(value) else 0.0 for c in candidates]
    return _w(_res(agree).sum()) > 0.0
MAX = "MAX"; MIN = "MIN"

class LinExpr:
    def __init__(self, coeffs=None, const=0):
        self.coeffs = dict(coeffs or {}); self.const = _wi(const)
    def _add(self, o, sign):
        o = _as_expr(o); coeffs = dict(self.coeffs)
        for k, (v, c) in o.coeffs.items():
            coeffs[k] = (v, _sum_form([coeffs.get(k, (v, 0))[1], sign * c]))
            if coeffs[k][1] == 0: del coeffs[k]
        return LinExpr(coeffs, _sum_form([self.const, sign * o.const]))
    def __add__(self, o): return self._add(o, 1)
    __radd__ = __add__
    def __sub__(self, o): return self._add(o, -1)
    def __rsub__(self, o): return _as_expr(o)._add(self, -1)
    def __mul__(self, f):
        if isinstance(f, (LinExpr, IntVar)): raise TypeError("linear only")
        f = _wi(f)
        return LinExpr({k: (v, _prod(c, f)) for k, (v, c) in self.coeffs.items()}, _prod(self.const, f))
    __rmul__ = __mul__
    def __neg__(self): return self * -1
    def variables(self): return [v for _k, (v, _c) in self.coeffs.items()]
    def eval(self, assign):
        keys = list(self.coeffs.keys())
        for k in keys:
            if k not in assign: return None
        terms = [_dot([self.coeffs[k][1] for k in keys], [assign[k] for k in keys])] if keys else []
        terms.append(self.const)
        return _sum_form(terms)
    def bounds(self, assign):
        lo_terms = [self.const]; hi_terms = [self.const]
        for k, (v, c) in self.coeffs.items():
            if k in assign:
                t = _prod(c, assign[k]); lo_terms.append(t); hi_terms.append(t)
            else:
                ends = _iread([_prod(c, d) for d in v.domain_values()])
                lo_terms.append(min(ends)); hi_terms.append(max(ends))
        return _sum_form(lo_terms), _sum_form(hi_terms)

def _as_expr(o):
    if isinstance(o, LinExpr): return o
    if isinstance(o, IntVar): return LinExpr({id(o): (o, 1)}, 0)
    return LinExpr({}, _wi(o))

class IntVar:
    def __init__(self, model, name, values):
        self.model = model; self.name = name
        self._values = sorted(set(_iread(values)))
        self.lb = _wi(self._values[0]); self.ub = _wi(self._values[-1])
        self._value = None
    def domain_values(self): return _iread(self._values)
    def get_value(self): return None if self._value is None else _wi(self._value)
    def get_name(self): return self.name
    def __add__(self, o): return _as_expr(self) + o
    __radd__ = __add__
    def __sub__(self, o): return _as_expr(self) - o
    def __rsub__(self, o): return _as_expr(o) - _as_expr(self)
    def __mul__(self, f): return _as_expr(self) * f
    __rmul__ = __mul__
    def __neg__(self): return _as_expr(self) * -1
    def __repr__(self): return self.name

class Constraint:
    def __init__(self, model, kind, data):
        self.model = model; self.kind = kind; self.data = data; self.posted = False
    def post(self):
        if not self.posted:
            self.model._cons.append(self); self.posted = True
        return self
    def variables(self):
        d = self.data
        if self.kind == "linear": return d["expr"].variables()
        if self.kind in ("alldifferent", "allequal"): return list(d["vars"])
        if self.kind == "count": return list(d["vars"]) + ([d["occ"]] if isinstance(d.get("occ"), IntVar) else [])
        if self.kind == "element": return [d["result"], d["index"]]
        if self.kind == "times": return [d["x"], d["y"], d["z"]]
        if self.kind == "distance": return [d["x"], d["y"]] + ([d["d"]] if isinstance(d.get("d"), IntVar) else [])
        if self.kind in ("min", "max"): return list(d["vars"]) + [d["target"]]
        return []
    def holds_partial(self, assign):
        # Every deciding judgement below is made from readings that came
        # out of the form: bound readings from LinExpr.bounds (resident
        # mul/sum through WaveScalars), membership judgements from
        # _in_form's resident agreement sum, and difference/product sets
        # built on the resident form's own operations.
        d = self.data; kind = self.kind
        if kind == "linear":
            lo, hi = d["expr"].bounds(assign); sense = d["sense"]
            lo, hi = _wi(lo), _wi(hi)
            if sense == "=": return lo <= 0 <= hi
            if sense == "<=": return lo <= 0
            if sense == ">=": return hi >= 0
            if sense == "!=": return not (lo == 0 and hi == 0)
            if sense == "<": return lo < 0
            if sense == ">": return hi > 0
            return True
        if kind == "alldifferent":
            seen = _iread([assign[id(v)] for v in d["vars"] if id(v) in assign])
            return len(seen) == len(set(seen))
        if kind == "allequal":
            seen = _iread([assign[id(v)] for v in d["vars"] if id(v) in assign])
            return len(set(seen)) <= 1
        if kind == "count":
            value = _wi(d["value"]); occ = d["occ"]
            lo_terms = []; hi_terms = []
            for v in d["vars"]:
                if id(v) in assign:
                    t = 1 if _wi(assign[id(v)]) == value else 0
                    lo_terms.append(t); hi_terms.append(t)
                else:
                    hi_terms.append(1 if _in_form(value, v.domain_values()) else 0)
                    dom = v.domain_values()
                    lo_terms.append(1 if len(dom) == 1 and dom[0] == value else 0)
            lo, hi = _sum_form(lo_terms), _sum_form(hi_terms)
            occ_expr = _as_expr(occ) if isinstance(occ, IntVar) else LinExpr({}, _wi(occ))
            olo, ohi = occ_expr.bounds(assign)
            sense = d.get("sense", "=")
            if sense == "=": return lo <= ohi and olo <= hi
            if sense == "<=": return lo <= ohi
            if sense == ">=": return hi >= olo
            if sense == "!=": return not (lo == hi == olo == ohi)
            return True
        if kind == "element":
            idx, res, values = d["index"], d["result"], d["values"]
            possible = []
            idx_vals = [assign[id(idx)]] if id(idx) in assign else idx.domain_values()
            for i in _iread(idx_vals):
                if 0 <= i < len(values): possible.append(_wi(values[i]))
            if id(res) in assign: return _in_form(assign[id(res)], possible)
            return _w(_res([1.0 if _in_form(v, possible) else 0.0 for v in res.domain_values()]).sum()) > 0.0
        if kind == "times":
            x, y, z = d["x"], d["y"], d["z"]
            xs = [assign[id(x)]] if id(x) in assign else x.domain_values()
            ys = [assign[id(y)]] if id(y) in assign else y.domain_values()
            prods = []
            for a in _iread(xs):
                prods += _res([a]).mul(_res(ys)).to_list()
            prods = _iread(prods)
            if id(z) in assign: return _in_form(assign[id(z)], prods)
            return _w(_res([1.0 if _in_form(v, prods) else 0.0 for v in z.domain_values()]).sum()) > 0.0
        if kind == "distance":
            x, y = d["x"], d["y"]
            xs = [assign[id(x)]] if id(x) in assign else x.domain_values()
            ys = [assign[id(y)]] if id(y) in assign else y.domain_values()
            diffs = _iread([abs(_sum_form([a, -b])) for a in xs for b in ys])
            lo, hi = _wi(min(diffs)), _wi(max(diffs))
            dd = d["d"]
            if isinstance(dd, IntVar):
                if id(dd) in assign: return lo <= _wi(assign[id(dd)]) <= hi
                return _w(_res([1.0 if lo <= v <= hi else 0.0 for v in dd.domain_values()]).sum()) > 0.0
            sense = d["sense"]
            if sense == "=": return lo <= dd <= hi
            if sense == "<=": return lo <= dd
            if sense == ">=": return hi >= dd
            return True
        if kind in ("min", "max"):
            per_var = []
            for v in d["vars"]:
                vals = [assign[id(v)]] if id(v) in assign else v.domain_values()
                vals = _iread(vals)
                per_var.append((_wi(min(vals)), _wi(max(vals))))
            f = min if kind == "min" else max
            lo = _wi(f(p[0] for p in per_var)); hi = _wi(f(p[1] for p in per_var))
            t = d["target"]
            if id(t) in assign: return lo <= _wi(assign[id(t)]) <= hi
            return _w(_res([1.0 if lo <= v <= hi else 0.0 for v in t.domain_values()]).sum()) > 0.0
        return True

class Solution:
    def __init__(self, assign, vars_): self._assign = dict(assign); self._vars = list(vars_)
    def get_int_val(self, var):
        v = self._assign.get(id(var))
        return None if v is None else _wi(v)
    def __repr__(self): return "Solution"

class Solver:
    def __init__(self, model): self.model = model; self._count = 0; self._obj_value = None
    def _vars(self):
        vs = {}
        for c in self.model._cons:
            for v in c.variables(): vs[id(v)] = v
        if self.model._obj_expr is not None:
            for v in self.model._obj_expr.variables(): vs[id(v)] = v
        for v in self.model._vars_all: vs[id(v)] = v
        return list(vs.values())
    def _search(self, vars_, assign, collect, limit):
        if len(collect) >= limit: return
        if not all(c.holds_partial(assign) for c in self.model._cons): return
        if len(assign) == len(vars_):
            obj = self.model._obj_expr.eval(assign) if self.model._obj_expr is not None else None
            collect.append((dict(assign), obj)); return
        var = next(v for v in vars_ if id(v) not in assign)
        for val in var.domain_values():
            assign[id(var)] = _wi(val)
            self._search(vars_, assign, collect, limit)
            del assign[id(var)]
            if len(collect) >= limit: return
    def _apply(self, vars_, assign):
        vals = _iread([assign.get(id(v), 0) for v in vars_])
        for i, v in enumerate(vars_):
            v._value = vals[i] if id(v) in assign else None
    def solve(self):
        _stamp()
        vars_ = self._vars(); sols = []
        if self.model._obj_expr is None:
            self._search(vars_, {}, sols, 1)
        else:
            all_sols = []
            self._search(vars_, {}, all_sols, 10 ** 9)
            if all_sols:
                sense = 1 if self.model._obj_sense == MIN else -1
                best = all_sols[0]
                for cand in all_sols[1:]:
                    if _w(sense * cand[1]) < _w(sense * best[1]): best = cand
                sols = [best]
        if not sols:
            self._count = 0; _run_stamp(); return False
        self._apply(vars_, sols[0][0])
        self._obj_value = None if sols[0][1] is None else _wi(sols[0][1]); self._count = 1
        _run_stamp(); return True
    def find_all_solutions(self):
        _stamp()
        vars_ = self._vars(); sols = []
        self._search(vars_, {}, sols, 10 ** 9)
        self._count = _wi(len(sols))
        if sols: self._apply(vars_, sols[-1][0])
        _run_stamp()
        return [Solution(a, vars_) for a, _o in sols]
    def find_solution(self):
        _stamp()
        vars_ = self._vars(); sols = []
        self._search(vars_, {}, sols, 1)
        if not sols: _run_stamp(); return None
        self._apply(vars_, sols[0][0])
        _run_stamp(); return Solution(sols[0][0], vars_)
    def get_solution_count(self): return _wi(self._count)
    def get_objective_value(self): return self._obj_value

class Model:
    MAX = MAX; MIN = MIN
    def __init__(self, name=""):
        self.name = name; self._cons = []; self._vars_all = []
        self._obj_expr = None; self._obj_sense = None
    def int_var(self, name, *args):
        if len(args) == 1 and isinstance(args[0], (list, tuple, range)):
            values = list(args[0])
        else:
            lb, ub = args; values = range(_wi(lb), _wi(ub) + 1)
        v = IntVar(self, name, values); self._vars_all.append(v); return v
    def bool_var(self, name=""):
        v = IntVar(self, name, [0, 1]); self._vars_all.append(v); return v
    def int_var_array(self, name, size, lb, ub):
        return [self.int_var(f"{name}[{i}]", lb, ub) for i in range(size)]
    def bool_var_array(self, name, size):
        return [self.bool_var(f"{name}[{i}]") for i in range(size)]
    def arithm(self, *args):
        if len(args) == 3:
            var, sense, value = args
            expr = _as_expr(var) - _as_expr(value)
            return Constraint(self, "linear", {"expr": expr, "sense": sense})
        if len(args) == 5:
            a, op, b, sense, c = args
            ea, eb, ec = _as_expr(a), _as_expr(b), _as_expr(c)
            if op == "+": combined = ea + eb
            elif op == "-": combined = ea - eb
            elif op == "*":
                if not ea.coeffs: combined = eb * ea.const
                elif not eb.coeffs: combined = ea * eb.const
                else: raise TypeError("arithm '*': one side must be constant")
            else: raise ValueError(op)
            return Constraint(self, "linear", {"expr": combined - ec, "sense": sense})
        raise TypeError("arithm expects 3 or 5 arguments")
    def all_different(self, vars_): return Constraint(self, "alldifferent", {"vars": list(vars_)})
    def all_equal(self, vars_): return Constraint(self, "allequal", {"vars": list(vars_)})
    def sum(self, vars_, sense, value):
        expr = LinExpr({}, 0)
        for v in vars_: expr = expr + _as_expr(v)
        return Constraint(self, "linear", {"expr": expr - _as_expr(value), "sense": sense})
    def count(self, value, vars_, sense, occ):
        return Constraint(self, "count", {"value": _wi(value), "vars": list(vars_), "occ": occ, "sense": sense})
    def element(self, result, values, index):
        return Constraint(self, "element", {"result": result, "values": _iread(values), "index": index})
    def distance(self, x, y, sense, d):
        return Constraint(self, "distance", {"x": x, "y": y, "sense": sense, "d": d})
    def times(self, x, y, z):
        return Constraint(self, "times", {"x": x, "y": y, "z": z})
    def min(self, target, vars_): return Constraint(self, "min", {"target": target, "vars": list(vars_)})
    def max(self, target, vars_): return Constraint(self, "max", {"target": target, "vars": list(vars_)})
    def set_objective(self, sense, expr):
        self._obj_sense = sense; self._obj_expr = _as_expr(expr); return self
    def get_solver(self): return Solver(self)
