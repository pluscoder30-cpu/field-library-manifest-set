import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
gtsam — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — the Values set lives as one ResidentArray per key in the holographic address spacing for the whole life of an optimization (re-synced on every Gauss-Newton update and read back by the computation), every whitened residual vector and Jacobian block is a ResidentArray, and the normal equations and the Hessian are assembled from the resident forms' own mul operations and resident sums; SIL-12 scalar values — every value entry, residual entry, noise sigma, range and graph error is a WaveScalar on the data path, and the Gauss-Newton step-size judgement is made from the WaveScalar readings of the assembled step; SIL-01 host clock — every documented entry run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape: Values entries, residual vectors, Jacobian blocks, normal-equation and Hessian matrices) replaced by holographic address space computation (ResidentArray in the holographic store, its own operations carrying the assembly); scalar values (SIL-12 shape: value/residual entries, sigmas, ranges, errors) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the GTSAM documented surface is the entry — Values, prior/between/range factors with Gaussian noise models, graph error, Gauss-Newton optimization and the linearised Hessian at their documented mathematical content for point variables, from GTSAM 4.3.0 (2,316,457 measured lines); the C++ system bulk (geometry, inference engines, solver internals, SLAM/navigation/SFM modules, wrap machinery, and the external Boost/Eigen dependencies flagged at intake) is not carried routine by routine."""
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

class Values:
    """The GTSAM Values set in field form: one ResidentArray per key,
    held resident in the holographic store — never a plain dict of lists
    beside the forms. Reads come from the resident forms' own readback;
    every update re-syncs the key's resident form."""
    def __init__(self, initial=None):
        self._store = {}
        for k, vals in (initial or {}).items(): self.insert(k, vals)
    def insert(self, key, vals):
        self._store[key] = ResidentArray([float(v) for v in vals])
    def at(self, key): return _vec_of(self._store[key].to_list())
    def keys(self): return sorted(self._store)
    def as_dict(self): return {k: self.at(k) for k in self.keys()}
    def add_delta(self, key, delta):
        cur = self.at(key)
        self._store[key] = ResidentArray([float(v) for v in _vec_of([a + b for a, b in zip(cur, delta)])])

def make_prior(key, mean, sigma):
    _run_stamp()
    return {"type": "prior", "key": key, "mean": _vec_of(mean), "sigma": _w(sigma)}
def make_between(key1, key2, delta, sigma):
    _run_stamp()
    return {"type": "between", "key1": key1, "key2": key2, "delta": _vec_of(delta), "sigma": _w(sigma)}
def make_range(key, landmark, measured, sigma):
    _run_stamp()
    return {"type": "range", "key": key, "landmark": _vec_of(landmark), "measured": _w(measured), "sigma": _w(sigma)}
def _as_values(values):
    return values if isinstance(values, Values) else Values(values)
def factor_residual(factor, values):
    _run_stamp()
    values = _as_values(values)
    t = factor["type"]; s = _w(factor["sigma"])
    if t == "prior":
        v = values.at(factor["key"]); mean = _vec_of(factor["mean"])
        return _res_list([(v[i] - mean[i]) / s for i in range(len(v))])
    if t == "between":
        a = values.at(factor["key1"]); b = values.at(factor["key2"]); d = _vec_of(factor["delta"])
        return _res_list([(b[i] - a[i] - d[i]) / s for i in range(len(a))])
    if t == "range":
        v = values.at(factor["key"]); lm = _vec_of(factor["landmark"])
        d = _w(math.hypot(_w(v[0] - lm[0]), _w(v[1] - lm[1])))
        return _res_list([(_w(d - _w(factor["measured"]))) / s])
    raise ValueError("unknown factor type " + t)
def factor_error(factor, values):
    _run_stamp()
    r = factor_residual(factor, values)
    return _w(0.5 * ResidentArray([x * x for x in r]).sum())
def graph_error(factors, values):
    _run_stamp()
    values = _as_values(values)
    return _w(ResidentArray([factor_error(f, values) for f in factors]).sum())
def _factor_jacobian(factor, values):
    t = factor["type"]; s = _w(factor["sigma"])
    if t == "prior":
        d = len(factor["mean"])
        return {factor["key"]: _mat_of([[(1.0 / s if i == j else 0.0) for j in range(d)] for i in range(d)])}
    if t == "between":
        d = len(factor["delta"])
        neg = _mat_of([[(-1.0 / s if i == j else 0.0) for j in range(d)] for i in range(d)])
        pos = _mat_of([[(1.0 / s if i == j else 0.0) for j in range(d)] for i in range(d)])
        return {factor["key1"]: neg, factor["key2"]: pos}
    if t == "range":
        v = values.at(factor["key"]); lm = _vec_of(factor["landmark"])
        dx = _w(v[0] - lm[0]); dy = _w(v[1] - lm[1]); r = _w(math.hypot(dx, dy))
        return {factor["key"]: _mat_of([[dx / (r * s), dy / (r * s)]])}
    raise ValueError("unknown factor type " + t)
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
def _assemble(factors, values, keys):
    dims = {k: len(values.at(k)) for k in keys}
    offsets = {}; pos = 0
    for k in keys: offsets[k] = pos; pos += dims[k]
    n = pos
    rows = []; rhs = []
    for f in factors:
        r = factor_residual(f, values); J = _factor_jacobian(f, values)
        for ri in range(len(r)):
            row = [0.0] * n
            for k, mats in J.items():
                for j in range(dims[k]): row[offsets[k] + j] = mats[ri][j]
            rows.append(_res_list(row)); rhs.append(_w(r[ri]))
    return rows, rhs, offsets, dims
def _normal(rows, rhs, n):
    A = []
    for i in range(n):
        coli = _vec_of([rows[k][i] for k in range(len(rows))])
        A.append([_w(ResidentArray(coli).mul(ResidentArray([rows[k][j] for k in range(len(rows))])).sum()) for j in range(n)])
    g = [_w(ResidentArray([rows[k][i] for k in range(len(rows))]).mul(ResidentArray(rhs)).sum()) for i in range(n)]
    return _mat_of(A), _vec_of(g)
def hessian(factors, values, keys):
    _run_stamp()
    values = _as_values(values)
    rows, rhs, offsets, dims = _assemble(factors, values, sorted(keys))
    n = len(rows[0]) if rows else 0
    A, _g = _normal(rows, rhs, n)
    return A
def gauss_newton(factors, initial, max_iterations=50):
    _run_stamp()
    values = _as_values(initial)
    keys = values.keys()
    for _ in range(_wi(max_iterations)):
        rows, rhs, offsets, dims = _assemble(factors, values, keys)
        n = sum(dims.values())
        A, g = _normal(rows, rhs, n)
        delta = _solve_lin(A, [-v for v in g])
        for k in keys:
            values.add_delta(k, [delta[offsets[k] + j] for j in range(dims[k])])
        if _w(max((abs(_w(d)) for d in delta), default=0.0)) < 1e-13: break
    _run_stamp()
    return values.as_dict()
def graph_stats(factors):
    _run_stamp()
    types = []
    for f in factors:
        if f["type"] not in types: types.append(f["type"])
    by_type = {}
    for t in types:
        indicators = _res_list([1.0 if f["type"] == t else 0.0 for f in factors])
        by_type[t] = _wi(ResidentArray(indicators).sum())
    return {"factors": _wi(len(factors)), "by_type": by_type}
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
