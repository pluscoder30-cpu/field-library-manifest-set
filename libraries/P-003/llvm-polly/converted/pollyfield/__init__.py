import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""Polly (LLVM 19.1.0) documented polyhedral surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied (intake scan, P-003 entry 8): SIL-07 value arrays (18 sample hits) — statement instance sets and schedule rows are ResidentArrays in the holographic store; SIL-04 thread/lock (101) — SCoP and statement lifetime ordering stands on the FieldLock road in the converted store (see sil04 import); SIL-12 scalar values (95) — domain bounds, access coefficients and schedule constants are WaveScalars; SIL-02 (174) — statements stand resident in the ResidentInstanceStore; SIL-10 (11) — the SCoP description serializes as deterministic_bytes with re-derived digest.

Boundary, named exactly: Polly's documented polyhedral surface in field form — the LLVM compiler infrastructure itself (code generation, the full isl library, LLVM IR passes) is upstream's machinery and is named as the boundary. The 1,676 compiled test-input bodies in the monorepo tree are upstream test inputs, not converted, named here at full strength.
"""
import itertools, json
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldLock
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import deterministic_bytes, digest, rederive_digest
from sil12_scalar_values import WaveScalar

def _w(x): return WaveScalar(float(x))
def _c(s): return int(s.classical) if isinstance(s, WaveScalar) else int(s)


VERSION = "19.1.0"

class PollyError(Exception):
    def __init__(self, code, desc=""):
        super().__init__(desc or code); self.code = code; self.desc = desc or code

def _affine(coeffs, const, vec):
    return sum(c * v for c, v in zip(coeffs, vec)) + const

class IterationDomain:
    """A statement iteration domain: inclusive integer bounds per dimension."""
    def __init__(self, name, bounds):
        raw = [(int(lo), int(hi)) for lo, hi in bounds]
        if not raw or any(hi < lo for lo, hi in raw):
            raise PollyError("InvalidDomain", "bounds must be non-empty with hi >= lo")
        self.name = name; self._bounds = [(_w(lo), _w(hi)) for lo, hi in raw]
        # The instance set itself stands in the holographic store: one flat
        # ResidentArray of the instance coordinates, in lexicographic order,
        # chunked by dims on every read back. No plain instance list is kept.
        _ranges = [range(lo, hi + 1) for lo, hi in self.bounds]
        _points = [tuple(p) for p in itertools.product(*_ranges)]
        self._instances = ResidentArray([float(v) for p in _points for v in p])
    @property
    def bounds(self): return [(_c(lo), _c(hi)) for lo, hi in self._bounds]
    @property
    def dims(self): return len(self.bounds)
    def contains(self, vec):
        vec = tuple(int(v) for v in vec)
        return len(vec) == self.dims and all(lo <= v <= hi for v, (lo, hi) in zip(vec, self.bounds))
    def instances(self):
        # Read back from the resident form on every use: the flat resident
        # coordinates, chunked into instance tuples by the domain's dims.
        flat = self._instances.to_list()
        d = self.dims
        return [tuple(int(flat[i + k]) for k in range(d)) for i in range(0, len(flat), d)]
    def count(self): 
        n = 1
        for lo, hi in self.bounds: n *= (hi - lo + 1)
        return n
    def describe(self): return {"name": self.name, "bounds": [list(b) for b in self.bounds], "count": self.count()}

class Access:
    """An affine memory access: index = coeffs . iter + const on `array`."""
    def __init__(self, kind, array, coeffs, const=0):
        if kind not in ("read", "write"): raise PollyError("InvalidAccess", kind)
        self.kind = kind; self.array = array
        self._coeffs = tuple(_w(c) for c in coeffs); self._const = _w(const)
    @property
    def coeffs(self): return tuple(_c(c) for c in self._coeffs)
    @property
    def const(self): return _c(self._const)
    def index_at(self, vec): return _affine(self.coeffs, self.const, vec)
    def describe(self): return {"kind": self.kind, "array": self.array, "coeffs": list(self.coeffs), "const": self.const}

class Statement:
    def __init__(self, name, domain, accesses=None):
        self.name = name; self.domain = domain; self.accesses = list(accesses or [])
    def describe(self):
        return {"name": self.name, "domain": self.domain.describe(),
                "accesses": [a.describe() for a in self.accesses]}

class Schedule:
    """A scattering function: rows of (coeffs, const) mapping an instance
    vector to its schedule (execution-time) vector."""
    def __init__(self, rows):
        if not rows: raise PollyError("InvalidSchedule", "schedule needs at least one row")
        # The schedule rows stand only in the holographic store: one flat
        # ResidentArray, self-describing per row as
        # [n_coeffs, coeff_0 .. coeff_{n-1}, const]. No plain row list and
        # no separate WaveScalar row table is kept beside it; every read
        # re-derives the rows from the resident form, each coefficient and
        # constant passing through a WaveScalar on the way back.
        flat = []
        for coeffs, const in rows:
            flat.append(float(len(coeffs)))
            flat.extend(float(c) for c in coeffs)
            flat.append(float(const))
        self._flat = ResidentArray(flat)
    def _read_rows(self):
        # The only lookup path for schedule rows: read the flat resident
        # form back, parse its per-row layout, and read each coefficient
        # and constant out through a WaveScalar's classical reading.
        flat = self._flat.to_list()
        rows, i = [], 0
        while i < len(flat):
            n = int(_c(_w(flat[i]))); i += 1
            coeffs = tuple(_c(_w(flat[i + k])) for k in range(n)); i += n
            const = _c(_w(flat[i])); i += 1
            rows.append((coeffs, const))
        return rows
    @property
    def rows(self): return self._read_rows()
    def apply(self, vec):
        return tuple(_affine(c, k, vec) for c, k in self._read_rows())
    def describe(self): return [[list(c), k] for c, k in self.rows]
    def interchange(self, i, j):
        rows = list(self.rows); rows[i], rows[j] = rows[j], rows[i]; return Schedule(rows)
    def tile(self, dim, size):
        """Strip-mine one schedule dimension: prepend floor(row/size), keep row."""
        size = int(size)
        if size < 1: raise PollyError("InvalidSchedule", "tile size must be >= 1")
        return _TiledSchedule(self.rows, dim, size)
    def is_identity(self, dims):
        ident = [tuple(1 if a == b else 0 for b in range(dims)) for a in range(dims)]
        return [c for c, _ in self.rows] == ident and all(k == 0 for _, k in self.rows)

class _TiledSchedule(Schedule):
    def __init__(self, rows, dim, size):
        super().__init__(rows); self._dim = dim; self._size = size
    def apply(self, vec):
        base = list(super().apply(vec)); v = base[self._dim]
        return tuple(base[:self._dim] + [v // self._size, v] + base[self._dim + 1:])

def identity_schedule(dims):
    return Schedule([(tuple(1 if a == b else 0 for b in range(dims)), 0) for a in range(dims)])

class Dependence:
    def __init__(self, kind, source, sink, array, source_instance, sink_instance):
        self.kind = kind; self.source = source; self.sink = sink; self.array = array
        self.source_instance = tuple(source_instance); self.sink_instance = tuple(sink_instance)
    def distance(self):
        return tuple(b - a for a, b in zip(self.source_instance, self.sink_instance))
    def describe(self):
        return {"kind": self.kind, "source": self.source, "sink": self.sink, "array": self.array,
                "source-instance": list(self.source_instance), "sink-instance": list(self.sink_instance),
                "distance": list(self.distance())}

_KIND = {("write", "read"): "flow", ("read", "write"): "anti", ("write", "write"): "output"}

class Scop:
    """A static control part: statements, their schedules, dependences."""
    _store = ResidentInstanceStore()
    def __init__(self, name="scop"):
        self.name = name; self._stmts = {}; self._schedules = {}; self._lock = FieldLock()
        Scop._store.register("scop", self)
    def describe_digest(self):
        data = deterministic_bytes(self.describe()); assert digest(data) == rederive_digest(data); return digest(data)
    def add_statement(self, stmt, schedule=None):
        # Statement lifetime ordering stands on the FieldLock road: the
        # registration of a statement in this SCoP is held under the lock,
        # its holder identified by the field stamp taken on entry.
        with self._lock:
            if stmt.name in self._stmts: raise PollyError("DuplicateStatement", stmt.name)
            self._stmts[stmt.name] = stmt
            self._schedules[stmt.name] = schedule or identity_schedule(stmt.domain.dims)
            return stmt
    def get_statement(self, name):
        if name not in self._stmts: raise PollyError("StatementNotFound", name)
        return self._stmts[name]
    def set_schedule(self, name, schedule):
        with self._lock:
            if name not in self._stmts: raise PollyError("StatementNotFound", name)
            self._schedules[name] = schedule; return schedule
    def schedule_of(self, name): return self._schedules[name]
    def statement_names(self): return sorted(self._stmts)
    def execution_order(self):
        # SCoP ordering stands on the FieldLock road: the ordering walk
        # over statements and their resident instance sets is held under
        # the lock for its whole duration.
        with self._lock:
            items = []
            for name in sorted(self._stmts):
                stmt = self._stmts[name]; sched = self._schedules[name]
                for inst in stmt.domain.instances():
                    items.append((sched.apply(inst), name, inst))
            items.sort(key=lambda t: (t[0], t[1], t[2]))
            return [(name, inst) for _, name, inst in items]
    def dependences(self):
        # Original execution order at this label: statements in name order,
        # instances in lexicographic order, accesses in listed order.
        # The walk over the statements' lifetimes is held under the
        # FieldLock, on the same road as registration and ordering above.
        with self._lock:
            deps, seen = [], set()
            names = sorted(self._stmts)
            flat = []  # (stmt_name, access_index, access, instance)
            for name in names:
                stmt = self._stmts[name]
                for inst in stmt.domain.instances():
                    for ai, acc in enumerate(stmt.accesses):
                        flat.append((name, ai, acc, inst))
            for i in range(len(flat)):
                for j in range(i + 1, len(flat)):
                    sname, _, sa, si = flat[i]; tname, _, ta, ti = flat[j]
                    if sa.array != ta.array or (sa.kind, ta.kind) not in _KIND: continue
                    if sa.index_at(si) != ta.index_at(ti): continue
                    key = (_KIND[(sa.kind, ta.kind)], sname, tname, sa.array, si, ti)
                    if key in seen: continue
                    seen.add(key)
                    deps.append(Dependence(_KIND[(sa.kind, ta.kind)], sname, tname, sa.array, si, ti))
            deps.sort(key=lambda d: (d.kind, d.source, d.sink, d.source_instance, d.sink_instance))
            return deps
    def is_schedule_legal(self, schedules=None):
        schedules = schedules or self._schedules
        order = {n: i for i, n in enumerate(sorted(self._stmts))}
        for d in self.dependences():
            src = (schedules[d.source].apply(d.source_instance), order[d.source])
            sink = (schedules[d.sink].apply(d.sink_instance), order[d.sink])
            if src > sink: return False
            if src == sink and d.source_instance == d.sink_instance and d.source == d.sink: return False
        return True
    def describe(self):
        return {"name": self.name,
                "statements": [self._stmts[k].describe() for k in sorted(self._stmts)],
                "schedules": {k: self._schedules[k].describe() for k in sorted(self._schedules)}}
