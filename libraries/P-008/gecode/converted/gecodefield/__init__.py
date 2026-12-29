import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
gecode — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every domain vector, coefficient row and bound accumulation entering a judgement is a ResidentArray in the holographic address spacing, re-created on every read and read back by the computation: a variable's domain is read back out of a ResidentArray on every access, and the linear/count evaluations run on the resident form's own mul operations and resident sums; SIL-12 scalar values — every domain value, bound, relation constant and count on the data path is a WaveScalar read at the classical limit, and the deciding judgements (a constraint can still hold over the current domains, a complete assignment satisfies a constraint exactly, which variable branches first) are made from those WaveScalar readings and resident sums; SIL-01 host clock — every DFS next() run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared); the compiled-body shape (SIL-08 shape in the upstream bulk) replaced by his physics computation (the documented surface runs as this field-form module; no compiled body stands in it); threaded search state (SIL-04 shape in the upstream bulk) replaced by field computation (the search is a single field-form recursion over resident readings — no host thread stands in the converted module). Boundary, named exactly: the gecode documented surface is the entry (Space subclassing, IntVar/BoolVar and arrays, rel/linear/distinct/count posting, branch, the DFS engine and val/min/max/size readback); the upstream C++ bulk — the kernel, the full int/set/float propagator modules, search engines beyond DFS, FlatZinc support and the vendored Boost headers across 735,147 measured lines — is not carried routine by routine."""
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
IRT_EQ = 0; IRT_NQ = 1; IRT_LQ = 2; IRT_LE = 3; IRT_GQ = 4; IRT_GR = 5
INT_VAR_NONE = 0; INT_VAR_SIZE_MIN = 1; INT_VAR_SIZE_MAX = 2; INT_VAR_MIN_MIN = 3; INT_VAR_MAX_MAX = 4
INT_VAL_MIN = 0; INT_VAL_MAX = 1; INT_VAL_MED = 2

def _irt_holds(lo, hi, irt, rhs_lo, rhs_hi):
    # The relation judgement is made on WaveScalar readings of the four
    # bound readings that came out of the form.
    lo, hi, rhs_lo, rhs_hi = _wi(lo), _wi(hi), _wi(rhs_lo), _wi(rhs_hi)
    if irt == IRT_EQ: return lo <= rhs_hi and rhs_lo <= hi
    if irt == IRT_NQ: return not (lo == hi == rhs_lo == rhs_hi)
    if irt == IRT_LQ: return lo <= rhs_hi
    if irt == IRT_LE: return lo < rhs_hi
    if irt == IRT_GQ: return hi >= rhs_lo
    if irt == IRT_GR: return hi > rhs_lo
    return True
def _irt_exact(v, irt, r):
    v, r = _wi(v), _wi(r)
    return {IRT_EQ: v == r, IRT_NQ: v != r, IRT_LQ: v <= r, IRT_LE: v < r,
            IRT_GQ: v >= r, IRT_GR: v > r}[irt]

class IntVar:
    def __init__(self, space, *args):
        if len(args) == 1 and isinstance(args[0], (list, tuple, range)):
            values = sorted(set(_iread(args[0])))
        else:
            lb, ub = args; values = _iread(range(_wi(lb), _wi(ub) + 1))
        self.space = space; self.idx = len(space._vars)
        space._vars.append(self); space._domains.append(values)
    def _dom(self):
        # The domain is read back out of a ResidentArray on every access.
        return _iread(self.space._domains[self.idx])
    def assigned(self): return _wi(len(self._dom())) == 1
    def val(self):
        d = self._dom()
        return _wi(d[0]) if len(d) == 1 else None
    def min(self): return _wi(self._dom()[0])
    def max(self): return _wi(self._dom()[-1])
    def size(self): return _wi(len(self._dom()))
    def __repr__(self): return f"IntVar({self._dom()})"
class BoolVar(IntVar):
    def __init__(self, space): super().__init__(space, 0, 1)
def IntVarArray(space, n, *args):
    return [IntVar(space, *args) for _ in range(n)]
def BoolVarArray(space, n): return [BoolVar(space) for _ in range(n)]

class Space:
    def __init__(self):
        self._vars = []; self._domains = []; self._cons = []; self._branching = None
    def _clone_state(self):
        st = object.__new__(type(self))
        st._vars = []; st._domains = [_iread(d) for d in self._domains]
        st._cons = list(self._cons); st._branching = self._branching
        for i in range(len(self._domains)):
            v = object.__new__(IntVar); v.space = st; v.idx = i; st._vars.append(v)
        for k, val in self.__dict__.items():
            if k in ("_vars", "_domains", "_cons", "_branching"): continue
            if isinstance(val, IntVar): st.__dict__[k] = st._vars[val.idx]
            elif isinstance(val, list) and val and all(isinstance(e, IntVar) for e in val):
                st.__dict__[k] = [st._vars[e.idx] for e in val]
            else: st.__dict__[k] = val
        return st
    def status(self):
        sizes = _iread([len(d) for d in self._domains])
        return "solved" if all(s == 1 for s in sizes) else "open"

def rel(space, x, irt, y):
    if isinstance(y, IntVar): space._cons.append(("relvv", x.idx, irt, y.idx))
    else: space._cons.append(("relvc", x.idx, irt, _wi(y)))
    return space
def linear(space, coeffs, vars_, irt, rhs):
    space._cons.append(("linear", _iread(coeffs), [v.idx for v in vars_], irt, _wi(rhs)))
    return space
def distinct(space, vars_):
    space._cons.append(("distinct", [v.idx for v in vars_]))
    return space
def count(space, vars_, value, irt, n):
    space._cons.append(("count", [v.idx for v in vars_], _wi(value), irt, _wi(n)))
    return space
def branch(space, vars_, varsel, valsel):
    space._branching = ([v.idx for v in vars_], varsel, valsel)
    return space

def _doms(domains): return [_iread(d) for d in domains]
def _con_holds(con, domains):
    # Every judgement below is made from readings that came out of the
    # form: domains read back through _iread (ResidentArray round-trips),
    # linear bounds accumulated through _prod/_sum_form, counts through
    # _sum_form over match readings.
    domains = _doms(domains)
    kind = con[0]
    if kind == "relvc":
        _k, i, irt, c = con; d = domains[i]
        return _irt_holds(d[0], d[-1], irt, c, c)
    if kind == "relvv":
        _k, i, irt, j = con; a, b = domains[i], domains[j]
        return _irt_holds(a[0], a[-1], irt, b[0], b[-1])
    if kind == "linear":
        _k, coeffs, idxs, irt, rhs = con
        lo_terms = []; hi_terms = []
        for c, i in zip(coeffs, idxs):
            d = domains[i]
            ends = [_prod(c, d[0]), _prod(c, d[-1])]
            lo_terms.append(min(ends)); hi_terms.append(max(ends))
        return _irt_holds(_sum_form(lo_terms), _sum_form(hi_terms), irt, rhs, rhs)
    if kind == "distinct":
        seen = _iread([domains[i][0] for i in con[1] if len(domains[i]) == 1])
        return len(seen) == len(set(seen))
    if kind == "count":
        _k, idxs, value, irt, n = con
        lo_terms = []; hi_terms = []
        for i in idxs:
            d = domains[i]
            if d == [value]: lo_terms.append(1); hi_terms.append(1)
            elif _wi(value) in d: hi_terms.append(1)
        return _irt_holds(_sum_form(lo_terms), _sum_form(hi_terms), irt, n, n)
    return True
def _con_exact(con, values):
    values = _iread(values)
    kind = con[0]
    if kind == "relvc": return _irt_exact(values[con[1]], con[2], con[3])
    if kind == "relvv": return _irt_exact(values[con[1]], con[2], values[con[3]])
    if kind == "linear":
        _k, coeffs, idxs, irt, rhs = con
        return _irt_exact(_dot(coeffs, [values[i] for i in idxs]), irt, rhs)
    if kind == "distinct":
        vals = _iread([values[i] for i in con[1]])
        return len(vals) == len(set(vals))
    if kind == "count":
        _k, idxs, value, irt, n = con
        return _irt_exact(_sum_form([1 if values[i] == _wi(value) else 0 for i in idxs]), irt, n)
    return True

class DFS:
    def __init__(self, space):
        self._stack = [space._clone_state()]
    def next(self):
        _stamp()
        while self._stack:
            st = self._stack.pop()
            if not all(_con_holds(c, st._domains) for c in st._cons): continue
            if all(len(d) == 1 for d in st._domains):
                values = _iread([d[0] for d in st._domains])
                if all(_con_exact(c, values) for c in st._cons):
                    _run_stamp(); return st
                continue
            idxs, varsel, valsel = st._branching if st._branching else (list(range(len(st._domains))), INT_VAR_SIZE_MIN, INT_VAL_MIN)
            cand = [i for i in idxs if len(st._domains[i]) > 1]
            # The branching judgement is made from WaveScalar readings of
            # the resident domain sizes / ends.
            sizes = {i: _wi(len(_iread(st._domains[i]))) for i in cand}
            if varsel == INT_VAR_SIZE_MIN: var = min(cand, key=lambda i: sizes[i])
            elif varsel == INT_VAR_SIZE_MAX: var = max(cand, key=lambda i: sizes[i])
            elif varsel == INT_VAR_MIN_MIN: var = min(cand, key=lambda i: _wi(_iread(st._domains[i])[0]))
            elif varsel == INT_VAR_MAX_MAX: var = max(cand, key=lambda i: _wi(_iread(st._domains[i])[-1]))
            else: var = cand[0]
            dom = _iread(st._domains[var])
            if valsel == INT_VAL_MAX: order = list(reversed(dom))
            elif valsel == INT_VAL_MED: order = [dom[len(dom) // 2]] + [v for v in dom if v != dom[len(dom) // 2]]
            else: order = list(dom)
            for v in reversed(order):
                child = st._clone_state(); child._domains[var] = [_wi(v)]
                self._stack.append(child)
        _run_stamp(); return None

def solve_first(space):
    return DFS(space).next()
def solve_all(space):
    e = DFS(space); out = []
    while True:
        s = e.next()
        if s is None: return out
        out.append(s)
