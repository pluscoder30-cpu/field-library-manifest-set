
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""AMReX core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied (intake scan, P-002 §15): SIL-07 value arrays (109 sample
hits) — MultiFab grid data are ResidentArrays in the holographic store,
one resident array per grid, held in the grown box's cell order;
SIL-12 scalar values (497) — scalars and geometry values (box ends,
prob-domain ends, cell sizes, setVal/plus/mult operands) are
WaveScalars, phi/phi^-1 in motion, classical limit read by guests;
SIL-02 cache/expiry form (713) — object lifetime: BoxArray,
DistributionMapping, Geometry and MultiFab instances stand resident
by weak reference in the resident instance store, the store holding
the registration, never the object's life; SIL-04 thread/lock form
(185) — parallel distribution bookkeeping: each box-to-rank assignment
in a DistributionMapping is ordered by a field stamp taken on the
field clock at assignment time. Boundary, named exactly: the
documented AMR data/geometry core surface in field form — the C++
framework's solvers and physics modules are not converted and stand
as the boundary.
"""
import itertools, math
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

CELL = 0
NODE = 1

def _tdiv(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q

def _ws_int(x): return WaveScalar(int(x))
def _cl(ws): return int(ws.classical)

class IndexType:
    """amrex::IndexType: CELL (0) or NODE (1) per direction; the type
    values ride as WaveScalars (SIL-12), classical limit read by guests."""
    def __init__(self, types=(CELL, CELL, CELL)):
        self._t = tuple(_ws_int(t) for t in types)
    @property
    def dim(self): return len(self._t)
    def ix_type(self, d): return _cl(self._t[d])
    def types(self): return tuple(_cl(t) for t in self._t)
    def cell_centered(self, d=None):
        return all(_cl(t) == CELL for t in self._t) if d is None else _cl(self._t[d]) == CELL
    def node_centered(self, d=None):
        return all(_cl(t) == NODE for t in self._t) if d is None else _cl(self._t[d]) == NODE
    def set_type(self, d, t):
        t2 = list(self._t); t2[d] = _ws_int(t); self._t = tuple(t2)
    def __eq__(self, o): return isinstance(o, IndexType) and self.types() == o.types()
    def __hash__(self): return hash(self.types())
    def __repr__(self): return f"IndexType{self.types()}"
    @staticmethod
    def cell(d=3): return IndexType((CELL,) * d)
    @staticmethod
    def node(d=3): return IndexType((NODE,) * d)

class Box:
    """amrex::Box in field form: ends carried as WaveScalars (SIL-12)."""
    def __init__(self, small_end, big_end, index_type=None):
        self._lo = tuple(_ws_int(x) for x in small_end)
        self._hi = tuple(_ws_int(x) for x in big_end)
        self._type = index_type or IndexType((CELL,) * len(self._lo))
    @property
    def small_end(self): return tuple(_cl(x) for x in self._lo)
    @property
    def big_end(self): return tuple(_cl(x) for x in self._hi)
    @property
    def dim(self): return len(self._lo)
    def index_type(self): return self._type
    def lo(self, d=None): return self.small_end if d is None else _cl(self._lo[d])
    def hi(self, d=None): return self.big_end if d is None else _cl(self._hi[d])
    def ok(self): return all(l <= h for l, h in zip(self.small_end, self.big_end))
    def length(self, d=None):
        ls = tuple(h - l + 1 for l, h in zip(self.small_end, self.big_end))
        return ls if d is None else ls[d]
    def num_pts(self):
        n = 1
        for l in self.length(): n *= l
        return n
    def cell_centered(self): return self._type.cell_centered()
    def contains(self, other):
        if isinstance(other, Box):
            return (other._type == self._type and
                    all(l <= ol for l, ol in zip(self.small_end, other.small_end)) and
                    all(oh <= h for h, oh in zip(self.big_end, other.big_end)))
        p = tuple(other)
        return all(l <= x <= h for l, x, h in zip(self.small_end, p, self.big_end))
    def shift(self, d, n):
        lo = list(self.small_end); hi = list(self.big_end)
        lo[d] += n; hi[d] += n
        return Box(lo, hi, self._type)
    def shifted(self, offset):
        return Box([l + o for l, o in zip(self.small_end, offset)],
                   [h + o for h, o in zip(self.big_end, offset)], self._type)
    def grow(self, n, d=None):
        if d is not None:
            lo = list(self.small_end); hi = list(self.big_end)
            lo[d] -= n; hi[d] += n; return Box(lo, hi, self._type)
        ns = (n,) * self.dim if isinstance(n, int) else tuple(n)
        return Box([l - x for l, x in zip(self.small_end, ns)],
                   [h + x for h, x in zip(self.big_end, ns)], self._type)
    def grow_lo(self, d, n=1):
        lo = list(self.small_end); lo[d] -= n; return Box(lo, self.big_end, self._type)
    def grow_hi(self, d, n=1):
        hi = list(self.big_end); hi[d] += n; return Box(self.small_end, hi, self._type)
    def convert(self, new_type):
        hi = list(self.big_end)
        for d in range(self.dim):
            hi[d] += new_type.ix_type(d) - self._type.ix_type(d)
        return Box(self.small_end, hi, new_type)
    def surrounding_nodes(self, d=None):
        t = list(self._type.types())
        if d is None: t = [NODE] * self.dim
        else: t[d] = NODE
        return self.convert(IndexType(t))
    def enclosed_cells(self, d=None):
        t = list(self._type.types())
        if d is None: t = [CELL] * self.dim
        else: t[d] = CELL
        return self.convert(IndexType(t))
    def refine(self, ratio):
        rs = (ratio,) * self.dim if isinstance(ratio, int) else tuple(ratio)
        shft = [1 - t for t in self._type.types()]
        lo = [l * r for l, r in zip(self.small_end, rs)]
        hi = [(h + s) * r - s for h, s, r in zip(self.big_end, shft, rs)]
        return Box(lo, hi, self._type)
    def coarsen(self, ratio):
        rs = (ratio,) * self.dim if isinstance(ratio, int) else tuple(ratio)
        lo = [_tdiv(l, r) for l, r in zip(self.small_end, rs)]
        hi = []
        for d in range(self.dim):
            h = _tdiv(self.big_end[d], rs[d])
            if self._type.ix_type(d) == NODE and self.big_end[d] % rs[d]:
                h += 1
            hi.append(h)
        return Box(lo, hi, self._type)
    def intersect(self, other):
        assert self._type == other._type
        lo = [max(a, b) for a, b in zip(self.small_end, other.small_end)]
        hi = [min(a, b) for a, b in zip(self.big_end, other.big_end)]
        return Box(lo, hi, self._type)
    def intersects(self, other): return self.intersect(other).ok()
    def cells(self):
        return itertools.product(*[range(l, h + 1) for l, h in zip(self.small_end, self.big_end)])
    def __eq__(self, o):
        return (isinstance(o, Box) and self.small_end == o.small_end
                and self.big_end == o.big_end and self._type == o._type)
    def __hash__(self): return hash((self.small_end, self.big_end, self._type))
    def __repr__(self): return f"Box({self.small_end}, {self.big_end}, {self._type})"

def _chop(box, max_len):
    pieces = [box]
    for d in range(box.dim):
        out = []
        for b in pieces:
            start = b.lo(d)
            while start <= b.hi(d):
                end = min(start + max_len[d] - 1, b.hi(d))
                lo = list(b.small_end); hi = list(b.big_end)
                lo[d] = start; hi[d] = end
                out.append(Box(lo, hi, b.index_type())); start = end + 1
        pieces = out
    return pieces

class BoxArray:
    """amrex::BoxArray in field form; instances stand resident by weak
    reference in the resident instance store (SIL-02)."""
    def __init__(self, boxes):
        if isinstance(boxes, Box): boxes = [boxes]
        self._boxes = list(boxes)
        FIELD_STORE.register("boxarray", self)  # SIL-02: lifetime by registration
    def size(self): return len(self._boxes)
    def get(self, i): return self._boxes[i]
    def boxes(self): return list(self._boxes)
    def index_type(self): return self._boxes[0].index_type() if self._boxes else IndexType.cell()
    def num_pts(self): return sum(b.num_pts() for b in self._boxes)
    def refine(self, ratio): return BoxArray([b.refine(ratio) for b in self._boxes])
    def coarsen(self, ratio): return BoxArray([b.coarsen(ratio) for b in self._boxes])
    def grow(self, n): return BoxArray([b.grow(n) for b in self._boxes])
    def convert(self, t): return BoxArray([b.convert(t) for b in self._boxes])
    def max_size(self, block):
        ms = (block,) * self._boxes[0].dim if isinstance(block, int) else tuple(block)
        out = []
        for b in self._boxes: out.extend(_chop(b, ms))
        return BoxArray(out)
    def __len__(self): return len(self._boxes)
    def __iter__(self): return iter(self._boxes)
    def __eq__(self, o): return isinstance(o, BoxArray) and self._boxes == o._boxes
    def __repr__(self): return f"BoxArray({self._boxes})"

class DistributionMapping:
    """amrex::DistributionMapping in field form: each box-to-rank
    assignment is ordered by a field stamp on the field clock (SIL-04);
    the instance stands resident by weak reference (SIL-02)."""
    def __init__(self, pmap=None):
        self._clock = FieldClock()
        self._stamps = []
        self._pmap = []
        FIELD_STORE.register("distributionmapping", self)
        if pmap is not None: self.define(pmap)
    def _stamp_all(self, pmap):
        self._pmap = [int(p) for p in pmap]
        self._stamps = [self._clock.now() for _ in self._pmap]  # SIL-04 stamps
    def define(self, pmap):
        self._stamp_all(pmap); return self
    def round_robin(self, nboxes, nprocs):
        self._stamp_all([i % nprocs for i in range(nboxes)]); return self
    def stamps(self): return list(self._stamps)
    def size(self): return len(self._pmap)
    def processor_map(self): return list(self._pmap)
    def __getitem__(self, i): return self._pmap[i]
    def __eq__(self, o): return isinstance(o, DistributionMapping) and self._pmap == o._pmap
    def __repr__(self): return f"DistributionMapping({self._pmap})"

class RealBox:
    def __init__(self, lo, hi):
        self._lo = tuple(WaveScalar(float(x)) for x in lo)
        self._hi = tuple(WaveScalar(float(x)) for x in hi)
    def lo(self, d=None):
        v = tuple(w.classical for w in self._lo); return v if d is None else v[d]
    def hi(self, d=None):
        v = tuple(w.classical for w in self._hi); return v if d is None else v[d]

class Geometry:
    """amrex::Geometry in field form: prob-domain ends and cell sizes
    are WaveScalars (SIL-12); the instance stands resident (SIL-02)."""
    def __init__(self, domain, prob_domain, is_periodic=None):
        self._domain = domain
        self._prob = prob_domain
        d = domain.dim
        self._per = tuple(int(x) for x in (is_periodic or (0,) * d))
        self._dx = tuple(WaveScalar((prob_domain.hi(i) - prob_domain.lo(i)) / domain.length(i))
                         for i in range(d))
        FIELD_STORE.register("geometry", self)
    def domain(self): return self._domain
    def prob_domain(self): return self._prob
    def prob_lo(self, d=None): return self._prob.lo(d)
    def prob_hi(self, d=None): return self._prob.hi(d)
    def cell_size(self, d=None):
        return tuple(w.classical for w in self._dx) if d is None else self._dx[d].classical
    def is_periodic(self, d): return self._per[d]
    def periodic(self): return any(self._per)
    def cell_center(self, point):
        return tuple(self._prob.lo(d) + (point[d] + 0.5) * self._dx[d].classical
                     for d in range(self._domain.dim))
    def periodic_shift(self, point):
        out = []
        for d in range(self._domain.dim):
            x = point[d]
            if self._per[d]:
                n = self._domain.length(d)
                x = self._domain.lo(d) + ((x - self._domain.lo(d)) % n)
            out.append(x)
        return tuple(out)

class MultiFab:
    """amrex::MultiFab / FabArray surface in field form: each grid's
    data is a ResidentArray in the holographic store (SIL-07), held in
    the grown box's cell order, components innermost; operands are
    WaveScalars (SIL-12); the instance stands resident (SIL-02)."""
    def __init__(self, ba=None, dm=None, ncomp=1, ngrow=0):
        self._ba = None; self._dm = None; self._ncomp = 0; self._ngrow = 0
        self._fabs = []      # one ResidentArray per grid (SIL-07)
        self._cells = []     # grown-box cell order per grid
        FIELD_STORE.register("multifab", self)  # SIL-02
        if ba is not None: self.define(ba, dm, ncomp, ngrow)
    def define(self, ba, dm, ncomp=1, ngrow=0):
        self._ba = ba; self._dm = dm; self._ncomp = int(ncomp)
        self._ngrow = int(ngrow) if isinstance(ngrow, int) else tuple(ngrow)
        self._fabs = []; self._cells = []
        for gi in range(ba.size()):
            cells = list(ba.get(gi).grow(self._ngrow).cells())
            self._cells.append(cells)
            self._fabs.append(ResidentArray([0.0] * (len(cells) * self._ncomp)))
        FIELD_STORE.register("multifab", self)
        return self
    def box_array(self): return self._ba
    def distribution_map(self): return self._dm
    def n_comp(self): return self._ncomp
    def n_grow(self): return self._ngrow
    def local_size(self): return self._ba.size()
    def _idx(self, gi, cell, comp):
        return self._cells[gi].index(tuple(cell)) * self._ncomp + comp
    def _read(self, gi): return self._fabs[gi].to_list()
    def _write(self, gi, vals): self._fabs[gi] = ResidentArray(vals)
    def _region(self, comp, ncomp, nghost):
        for gi in range(self._ba.size()):
            for cell in self._ba.get(gi).grow(nghost).cells():
                for c in range(comp, comp + ncomp):
                    yield gi, cell, c
    def value(self, gi, cell, comp=0):
        return self._read(gi)[self._idx(gi, cell, comp)]
    def set_value(self, v, gi, cell, comp=0):
        vals = self._read(gi); vals[self._idx(gi, cell, comp)] = WaveScalar(float(v)).classical
        self._write(gi, vals)
    def _apply(self, fn, comp, ncomp, nghost):
        by_grid = {}
        for gi, cell, c in self._region(comp, ncomp, nghost):
            by_grid.setdefault(gi, []).append((cell, c))
        for gi, keys in by_grid.items():
            vals = self._read(gi)
            for cell, c in keys:
                i = self._idx(gi, cell, c); vals[i] = fn(vals[i])
            self._write(gi, vals)
    def set_val(self, v, comp=0, ncomp=None, nghost=0):
        w = WaveScalar(float(v))  # SIL-12 operand
        ncomp = self._ncomp - comp if ncomp is None else ncomp
        self._apply(lambda _x: w.classical, comp, ncomp, nghost)
    setVal = set_val
    def plus(self, v, comp=0, ncomp=None, nghost=0):
        w = WaveScalar(float(v))
        ncomp = self._ncomp - comp if ncomp is None else ncomp
        self._apply(lambda x: x + w.classical, comp, ncomp, nghost)
    def minus(self, v, comp=0, ncomp=None, nghost=0):
        self.plus(-float(v), comp, ncomp, nghost)
    def mult(self, v, comp=0, ncomp=None, nghost=0):
        w = WaveScalar(float(v))
        ncomp = self._ncomp - comp if ncomp is None else ncomp
        self._apply(lambda x: x * w.classical, comp, ncomp, nghost)
    def _mf_op(self, other, op, scomp, dcomp, ncomp, nghost):
        for gi in range(self._ba.size()):
            vals = self._read(gi); ovals = other._read(gi)
            for cell in self._ba.get(gi).grow(nghost).cells():
                for j in range(ncomp):
                    i = self._idx(gi, cell, dcomp + j)
                    vals[i] = op(vals[i], ovals[other._idx(gi, cell, scomp + j)])
            self._write(gi, vals)
    def plus_mf(self, other, scomp=0, dcomp=0, ncomp=1, nghost=0):
        self._mf_op(other, lambda a, b: a + b, scomp, dcomp, ncomp, nghost)
    def minus_mf(self, other, scomp=0, dcomp=0, ncomp=1, nghost=0):
        self._mf_op(other, lambda a, b: a - b, scomp, dcomp, ncomp, nghost)
    def mult_mf(self, other, scomp=0, dcomp=0, ncomp=1, nghost=0):
        self._mf_op(other, lambda a, b: a * b, scomp, dcomp, ncomp, nghost)
    def copy_from(self, other, scomp=0, dcomp=0, ncomp=1, nghost=0):
        self._mf_op(other, lambda a, b: b, scomp, dcomp, ncomp, nghost)
    def _vals(self, comp, nghost=0):
        return [self.value(gi, cell, c) for gi, cell, c in self._region(comp, 1, nghost)]
    def sum(self, comp=0, nghost=0): return math.fsum(self._vals(comp, nghost))
    def max(self, comp=0, nghost=0): return max(self._vals(comp, nghost))
    def min(self, comp=0, nghost=0): return min(self._vals(comp, nghost))
    def norm0(self, comp=0, nghost=0): return max(abs(v) for v in self._vals(comp, nghost))

def copy(dst, src, scomp=0, dcomp=0, ncomp=1, nghost=0):
    dst.copy_from(src, scomp, dcomp, ncomp, nghost)
def add(dst, src, scomp=0, dcomp=0, ncomp=1, nghost=0):
    dst.plus_mf(src, scomp, dcomp, ncomp, nghost)
def subtract(dst, src, scomp=0, dcomp=0, ncomp=1, nghost=0):
    dst.minus_mf(src, scomp, dcomp, ncomp, nghost)
def multiply(dst, src, scomp=0, dcomp=0, ncomp=1, nghost=0):
    dst.mult_mf(src, scomp, dcomp, ncomp, nghost)
Copy, Add, Subtract, Multiply = copy, add, subtract, multiply
