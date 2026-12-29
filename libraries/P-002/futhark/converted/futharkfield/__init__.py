import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""Futhark core documented language surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
Roads (intake scan P-002 section 20, sample of 200 files): SIL-07 value arrays 642 hits - arrays are ResidentArrays in the holographic store, kernels in motion form: every numeric array enters a ResidentArray, the kernel reads its elements back from that resident form, and its result lands in a ResidentArray and is read back from it; SIL-12 scalar values 2189 hits - scalars and operator results are WaveScalars: operands are read through WaveScalars, the operation resolves on those readings, and the result is constructed as a WaveScalar and read back through it; SIL-05 RNG seed 39 hits - the RNG surface is drawn from the phi-ratio walk.
Boundary, named exactly: the conversion is the Futhark data-parallel array surface in field form - the language semantics (map, reduce, scan, filter, scatter, histogram surface, array value model, scalar/operator surface, RNG surface), not the Haskell compiler machinery. The compiler's own build is the host's and is named as the boundary; no upstream Haskell suite is claimed.
Guest carriage, named exactly: elements that are not int/float (strings, pairs, nested rows as structure) cannot land in the numeric ResidentArray/WaveScalar forms; they are carried as guest values beside the form and no judgement is made from that carriage - every numeric quantity, index, count and accumulator is read from the resident form or a WaveScalar.
"""
import math as _math
from sil05_rng_seed import PhiWalkRNG
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
def _is_num(v): return isinstance(v, (int, float)) and not isinstance(v, bool)
def _is_num_seq(a): return all(_is_num(v) for v in a)
def _res(a): return ResidentArray([float(v) for v in a])
def _cast(v, template):
    if _is_num(template) and isinstance(template, int) and float(v) == int(v): return int(v)
    return v
def _read(res, template):
    return [_cast(v, t) for v, t in zip(res.to_list(), template)]
def _out(values, template=None):
    # Land a numeric result in the holographic store and read it back.
    if template is None: template = values
    return _read(_res(values), template)
def _enter(a):
    # Enter a numeric array into the resident form; return (resident, values read back from it).
    res = _res(a)
    return res, _read(res, list(a))
def _scalar(x):
    # Enter a scalar into the waveform form; return its reading.
    return WaveScalar(float(x)).classical
def _num_out(result, *operands):
    # Construct the result as a WaveScalar and read it back, cast by the operands' kind.
    v = WaveScalar(float(result)).classical
    return int(v) if float(v) == int(v) and all(isinstance(o, int) and not isinstance(o, bool) for o in operands) else v
def make_array(values):
    vals = list(values)
    if _is_num_seq(vals):
        return _out([float(v) for v in vals], vals)
    return vals
def to_list(a): return list(a)
def length(a): return int(WaveScalar(float(len(a))).classical)
def is_empty(a): return length(a) == 0
def iota(n):
    count = int(_scalar(n))
    return _out([float(v) for v in range(count)], [0] * count)
def replicate(n, x):
    count = int(_scalar(n))
    if _is_num(x): return _out([float(x)] * count, [x] * count)
    return [x for _ in range(count)]
def tabulate(n, f):
    idx = iota(n)
    vals = [f(i) for i in idx]
    if _is_num_seq(vals): return _out([float(v) for v in vals], vals)
    return vals
def head(a):
    if _is_num_seq(a) and a:
        _, vals = _enter(a); return vals[0]
    return a[0]
def tail(a):
    if _is_num_seq(a):
        _, vals = _enter(a); return _out([float(v) for v in vals[1:]], list(a)[1:])
    return list(a[1:])
def last(a):
    if _is_num_seq(a) and a:
        _, vals = _enter(a); return vals[-1]
    return a[-1]
def take(n, a):
    count = int(_scalar(n))
    if _is_num_seq(a):
        _, vals = _enter(a); return _out([float(v) for v in vals[:count]], list(a)[:count])
    return list(a[:count])
def drop(n, a):
    count = int(_scalar(n))
    if _is_num_seq(a):
        _, vals = _enter(a); return _out([float(v) for v in vals[count:]], list(a)[count:])
    return list(a[count:])
def reverse(a):
    if _is_num_seq(a):
        _, vals = _enter(a); return _out([float(v) for v in reversed(vals)], list(reversed(list(a))))
    return list(reversed(a))
def concat(a, b):
    if _is_num_seq(a) and _is_num_seq(b):
        _, va = _enter(a); _, vb = _enter(b)
        joined = va + vb
        return _out([float(v) for v in joined], list(a) + list(b))
    return list(a) + list(b)
def flatten(a):
    if a and all(_is_num_seq(row) for row in a):
        flat = [x for row in a for x in _enter(row)[1]]
        return _out([float(v) for v in flat], flat)
    flat = [x for row in a for x in row]
    return flat
def transpose(a):
    if not a: return []
    if all(_is_num_seq(row) for row in a):
        rows = [_enter(row)[1] for row in a]
        cols = [[row[i] for row in rows] for i in range(len(rows[0]))]
        return [_out([float(v) for v in col], col) for col in cols]
    return [[row[i] for row in a] for i in range(len(a[0]))]
def reshape(shape, a):
    rows_n = int(_scalar(shape[0])); cols_n = int(_scalar(shape[1]))
    flat = list(a)
    if _is_num_seq(flat):
        _, vals = _enter(flat)
        out = []; idx = 0
        for _ in range(rows_n):
            row = vals[idx:idx + cols_n]; idx += cols_n
            out.append(_out([float(v) for v in row], row))
        return out
    out = []; idx = 0
    for _ in range(rows_n): out.append(flat[idx:idx + cols_n]); idx += cols_n
    return out
def indices(a): return iota(length(a))
def map_(f, a):
    if _is_num_seq(a):
        _, vals = _enter(a)
        mapped = [f(x) for x in vals]
        if _is_num_seq(mapped): return _out([float(v) for v in mapped], mapped)
        return mapped
    return [f(x) for x in a]
def map2(f, a, b):
    if _is_num_seq(a) and _is_num_seq(b):
        _, va = _enter(a); _, vb = _enter(b)
        mapped = [f(x, y) for x, y in zip(va, vb)]
        if _is_num_seq(mapped): return _out([float(v) for v in mapped], mapped)
        return mapped
    return [f(x, y) for x, y in zip(a, b)]
def zip_(a, b): return list(zip(a, b))
def unzip(pairs): return [p[0] for p in pairs], [p[1] for p in pairs]
def reduce_(op, ne, a):
    if _is_num_seq(a) and _is_num(ne):
        _, vals = _enter(a)
        acc = WaveScalar(float(ne))
        for x in vals:
            acc = WaveScalar(float(op(acc.classical, x)))
        return _cast(acc.classical, ne)
    acc = ne
    for x in a: acc = op(acc, x)
    return acc
def reduce_comm(op, ne, a): return reduce_(op, ne, a)
def scan(op, ne, a):
    if _is_num_seq(a) and _is_num(ne):
        _, vals = _enter(a)
        acc = WaveScalar(float(ne)); partials = []
        for x in vals:
            acc = WaveScalar(float(op(acc.classical, x)))
            partials.append(acc.classical)
        return _out(partials, [int(p) if float(p) == int(p) else p for p in partials])
    out = []; acc = ne
    for x in a: acc = op(acc, x); out.append(acc)
    return out
def filter_(p, a):
    if _is_num_seq(a):
        _, vals = _enter(a)
        kept = [x for x in vals if p(x)]
        return _out([float(v) for v in kept], kept)
    return [x for x in a if p(x)]
def partition(p, a):
    if _is_num_seq(a):
        _, vals = _enter(a)
        yes = [x for x in vals if p(x)]; no = [x for x in vals if not p(x)]
        return _out([float(v) for v in yes], yes), _out([float(v) for v in no], no)
    return filter_(p, a), filter_(lambda x: not p(x), a)
def scatter(dest, idxs, vals):
    if _is_num_seq(dest) and _is_num_seq(vals) and _is_num_seq(idxs):
        _, out = _enter(dest); _, ivals = _enter(vals); _, iidx = _enter(idxs)
        for i, v in zip(iidx, ivals): out[int(WaveScalar(float(i)).classical)] = v
        return _out([float(v) for v in out], list(dest))
    out = list(dest)
    for i, v in zip(idxs, vals): out[i] = v
    return out
def scatter_add(dest, idxs, vals):
    if _is_num_seq(dest) and _is_num_seq(vals) and _is_num_seq(idxs):
        _, out = _enter(dest); _, ivals = _enter(vals); _, iidx = _enter(idxs)
        for i, v in zip(iidx, ivals):
            j = int(WaveScalar(float(i)).classical)
            out[j] = _num_out(WaveScalar(float(out[j])).classical + WaveScalar(float(v)).classical, out[j], v)
        return _out([float(v) for v in out], list(dest))
    out = list(dest)
    for i, v in zip(idxs, vals): out[i] = out[i] + v
    return out
def histogram(num_bins, idxs, vals):
    bins_n = int(_scalar(num_bins))
    if _is_num_seq(idxs) and _is_num_seq(vals):
        _, iidx = _enter(idxs); _, ivals = _enter(vals)
        res = _res([0.0] * bins_n)
        for i, v in zip(iidx, ivals):
            cur = res.to_list()
            j = int(WaveScalar(float(i)).classical)
            cur[j] = WaveScalar(float(cur[j]) + float(WaveScalar(float(v)).classical)).classical
            res = _res(cur)
        return _out(res.to_list(), [0] * bins_n)
    out = [0] * bins_n
    for i, v in zip(idxs, vals): out[i] += v
    return out
def sort(a):
    if _is_num_seq(a):
        _, vals = _enter(a)
        ordered = sorted(vals)
        return _out([float(v) for v in ordered], ordered)
    return sorted(a)
def sort_by_key(key, a):
    if _is_num_seq(a):
        _, vals = _enter(a)
        ordered = sorted(vals, key=key)
        return _out([float(v) for v in ordered], ordered)
    return sorted(a, key=key)
def rotate(k, a):
    if not a: return []
    if _is_num_seq(a):
        _, vals = _enter(a)
        kk = int(WaveScalar(float(k)).classical) % length(vals)
        turned = vals[kk:] + vals[:kk]
        return _out([float(v) for v in turned], turned)
    kk = k % len(a); return list(a[kk:]) + list(a[:kk])
def range_(lo, hi, step=1):
    vals = list(range(lo, hi, step))
    return _out([float(v) for v in vals], vals)
def add(x, y): return _num_out(WaveScalar(float(x)).classical + WaveScalar(float(y)).classical, x, y)
def sub(x, y): return _num_out(WaveScalar(float(x)).classical - WaveScalar(float(y)).classical, x, y)
def mul(x, y): return _num_out(WaveScalar(float(x)).classical * WaveScalar(float(y)).classical, x, y)
def div(x, y): return _num_out(WaveScalar(float(x)).classical / WaveScalar(float(y)).classical, x, y)
def idiv(x, y): return _num_out(WaveScalar(float(x)).classical // WaveScalar(float(y)).classical, x, y)
def mod(x, y): return _num_out(WaveScalar(float(x)).classical % WaveScalar(float(y)).classical, x, y)
def pow_(x, y): return _num_out(WaveScalar(float(x)).classical ** WaveScalar(float(y)).classical, x, y)
def neg(x): return _num_out(-WaveScalar(float(x)).classical, x)
def abs_(x): return _num_out(abs(WaveScalar(float(x)).classical), x)
def min_(x, y):
    xw = WaveScalar(float(x)); yw = WaveScalar(float(y))
    return _num_out(xw.classical if xw.classical <= yw.classical else yw.classical, x, y)
def max_(x, y):
    xw = WaveScalar(float(x)); yw = WaveScalar(float(y))
    return _num_out(xw.classical if xw.classical >= yw.classical else yw.classical, x, y)
def sqrt_(x): return _num_out(_math.sqrt(WaveScalar(float(x)).classical), x)
def sign(x):
    r = WaveScalar(float(x)).classical
    return int(WaveScalar(float((r > 0) - (r < 0))).classical)
def even(x): return int(WaveScalar(float(x)).classical) % 2 == 0
def odd(x): return int(WaveScalar(float(x)).classical) % 2 != 0
def rng_stream(seed, n): return PhiWalkRNG(seed).stream(n)
def rng_uniform(seed, n): return PhiWalkRNG(seed).stream(n)
def rng_replay(seed, n): return PhiWalkRNG(seed).replay(n)
