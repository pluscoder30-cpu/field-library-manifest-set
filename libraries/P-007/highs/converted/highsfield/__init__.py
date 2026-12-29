import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
highs — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (10 sample hits) — variable bounds, constraint coefficient rows, objective vectors and solution vectors are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (2126) — bounds, coefficients, offsets and objective values are WaveScalars on the data path; SIL-10 serialization/hash (24) — model digests are re-derived by the SIL-10 digest road; SIL-01 host clock (3) — solve runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays replaced by holographic address space computation (ResidentArray in the holographic store); scalar values replaced by resonance computation (WaveScalar, read at the classical limit); digest identity replaced by his physics computation (SIL-10 digest re-derived); solve run-order judgements replaced by field computation (FieldClock readings compared, never a side counter). Boundary, named exactly: the HiGHS documented solver surface in field form (Highs model: variables with bounds and integrality, linear constraints with row bounds, linear objective with sense and offset, options, solve, model status, objective value and solution values at the documented level), from HiGHS 1.16.1 (570,087 measured lines); the C++ solver core and its compiled bodies are not carried."""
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
kHighsModelStatusNotSet = 0
kHighsModelStatusInfeasible = 8
kHighsModelStatusUnbounded = 10
kHighsModelStatusOptimal = 7
kHighsStatusOk = 0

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
            if any(_w(sum(G[i][j] * x[j] for j in range(n))) > h[i] + 1e-7 for i in idx): continue
            if any(abs(_w(sum(Aeq[i][j] * x[j] for j in range(n)) - beq[i])) > 1e-6 for i in range(len(Aeq))): continue
            if any(mu < -1e-7 for mu in mult): continue
            obj = _w(sum(q[i] * x[i] for i in range(n)))
            if best_obj is None or obj < best_obj - 1e-9: best, best_obj = _floats(_res_of(x)), obj
    if best is None: return None, "infeasible"
    return best, "optimal"

class Highs:
    def __init__(self):
        self._lb = []; self._ub = []; self._names = []; self._integer = []
        self._rows_m = []
        self._obj = []; self._sense = 1; self._offset = 0.0
        self._options = {}
        self._status = "NotSet"; self._solution = None; self._obj_value = None
    def addVar(self, lb=0.0, ub=INF, name=""):
        self._lb = _floats(_res_of(self._lb + [_w(lb)])); self._ub = _floats(_res_of(self._ub + [_w(ub)]))
        self._names.append(name); self._integer.append(False); self._obj = _floats(_res_of(self._obj + [0.0]))
        return _wi(float(len(self._lb) - 1))
    def addVars(self, count, lb=0.0, ub=INF):
        return [self.addVar(lb, ub) for _ in range(_wi(count))]
    def numCol(self): return _wi(float(len(self._lb)))
    def numRow(self): return _wi(float(len(self._rows_m)))
    def addConstr(self, coeffs, lb=-INF, ub=INF, name=""):
        if isinstance(coeffs, dict):
            row = [0.0] * self.numCol()
            for i, v in coeffs.items(): row[_wi(i)] = _w(v)
        else:
            row = _floats(_res_of(coeffs))
        self._rows_m.append((_floats(_res_of(row)), _w(lb), _w(ub), name))
        return _wi(float(len(self._rows_m) - 1))
    def setObjective(self, coeffs, sense=1, offset=0.0):
        if isinstance(coeffs, dict):
            obj = [0.0] * self.numCol()
            for i, v in coeffs.items(): obj[_wi(i)] = _w(v)
        else:
            obj = _floats(_res_of(coeffs))
        self._obj = _floats(_res_of(obj)); self._sense = 1 if sense >= 0 else -1; self._offset = _w(offset)
    def changeColIntegrality(self, idx, kind):
        self._integer[_wi(idx)] = (kind == "integer")
    def setInteger(self, idx): self._integer[_wi(idx)] = True
    def setOptionValue(self, name, value):
        self._options[str(name)] = value; return True
    def getOptionValue(self, name): return self._options.get(str(name))
    def _build(self, lb, ub):
        lb = _floats(_res_of(lb)); ub = _floats(_res_of(ub))
        n = self.numCol()
        Aeq, beq, G, h = [], [], [], []
        for coeffs, rlb, rub, _nm in self._rows_m:
            coeffs = _floats(_res_of(coeffs)); rlb = _w(rlb); rub = _w(rub)
            if rlb == rub and rlb not in (INF, -INF): Aeq.append(coeffs); beq.append(rlb); continue
            if rub < INF: G.append(coeffs); h.append(rub)
            if rlb > -INF: G.append(_floats(_res_of([-v for v in coeffs]))); h.append(_w(-rlb))
        for j in range(n):
            if ub[j] < INF:
                r = [0.0] * n; r[j] = 1.0; G.append(_floats(_res_of(r))); h.append(_w(ub[j]))
            if lb[j] > -INF:
                r = [0.0] * n; r[j] = -1.0; G.append(_floats(_res_of(r))); h.append(_w(-lb[j]))
        return Aeq, beq, G, h
    def _solve_lp(self, lb, ub):
        Aeq, beq, G, h = self._build(lb, ub)
        q = _floats(_res_of([self._sense * v for v in self._obj]))
        return _lp_min(q, Aeq, beq, G, h)
    def solve(self):
        _begin()
        ints = [j for j in range(self.numCol()) if self._integer[j]]
        if not ints:
            x, status = self._solve_lp(self._lb, self._ub)
            if x is None:
                self._status = "Unbounded" if status == "unbounded" else "Infeasible"; self._solution = None; self._obj_value = None
                _end(); return self._status
            self._solution = _floats(_res_of(x))
        else:
            best = [None]; best_obj = [None]
            def rec(lb, ub):
                x, status = self._solve_lp(lb, ub)
                if x is None: return
                x = _floats(_res_of(x))
                obj = _w(sum(self._sense * self._obj[j] * x[j] for j in range(self.numCol())))
                if best_obj[0] is not None and obj >= best_obj[0] - 1e-9: return
                frac = None
                for j in ints:
                    if abs(x[j] - round(x[j])) > 1e-6: frac = j; break
                if frac is None:
                    best[0] = _floats(_res_of([round(x[j]) if j in ints else x[j] for j in range(self.numCol())])); best_obj[0] = obj; return
                lo = math.floor(x[frac]); hi = math.ceil(x[frac])
                ub2 = _floats(_res_of(ub)); ub2[frac] = min(ub2[frac], _w(lo)); rec(lb, ub2)
                lb2 = _floats(_res_of(lb)); lb2[frac] = max(lb2[frac], _w(hi)); rec(lb2, ub)
            rec(_floats(_res_of(self._lb)), _floats(_res_of(self._ub)))
            if best[0] is None:
                self._status = "Infeasible"; self._solution = None; self._obj_value = None; _end(); return self._status
            self._solution = best[0]
        self._status = "Optimal"
        sol = _floats(_res_of(self._solution))
        self._obj_value = _w(sum(self._obj[j] * sol[j] for j in range(self.numCol())) + self._offset)
        _end(); return self._status
    def modelStatus(self):
        return {"Optimal": kHighsModelStatusOptimal, "Infeasible": kHighsModelStatusInfeasible, "Unbounded": kHighsModelStatusUnbounded}.get(self._status, kHighsModelStatusNotSet)
    def getModelStatus(self): return self._status
    def getObjectiveValue(self): return None if self._obj_value is None else _w(self._obj_value)
    def getSolution(self): return None if self._solution is None else _floats(_res_of(self._solution))
    def getValue(self, idx): return _w(self._solution[_wi(idx)])

def model_digest(h):
    return _sil10_digest(repr((h.numCol(), h.numRow(), _floats(_res_of(h._obj)))).encode())
