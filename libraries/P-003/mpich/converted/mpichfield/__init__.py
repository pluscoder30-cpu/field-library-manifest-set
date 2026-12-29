import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""MPICH 4.2.3 — the documented MPI surface it implements, converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied (intake scan, P-003 entry 10): SIL-07 value arrays (114 sample hits) — message payloads and collective value buffers are ResidentArrays in the holographic store, and every delivered payload and collective result is read back from its ResidentArray; SIL-04 thread/lock (13) — the FieldLock is held around enqueue, and mailbox ordering is carried by field stamps taken on a FieldClock and compared through the clock road; SIL-12 scalar values (1) — ranks, tags and status counts are WaveScalars, and every rank judgement is read from the WaveScalar form; SIL-02 (16) — communicators stand resident in the ResidentInstanceStore; SIL-10 serialization/hash (54) — message payloads serialize as deterministic bytes with re-derived digest.

Boundary, named exactly: the documented MPI surface MPICH implements, in miniature at the surface label, in field form — the full MPI implementation machinery (devices, the ch4 netmods, process launch, the Fortran/CXX bindings machinery) is not converted and is named as the boundary. The 8 .pyc bodies under maint/ in the fetched tree are upstream maintenance scripts' bytecode, not converted, named here at full strength.
"""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldLock
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import deterministic_bytes, digest, rederive_digest
from sil12_scalar_values import WaveScalar

def _w(x): return WaveScalar(float(x))
def _c(s): return int(s.classical) if isinstance(s, WaveScalar) else int(s)
def _restore(resident, kinds):
    """Read a payload back from its ResidentArray, restoring guest types."""
    return [int(v) if k else float(v) for v, k in zip(resident.to_list(), kinds)]
def _resident_of(values):
    """Land one numeric buffer in the holographic store; return (ResidentArray, kinds)."""
    vals = list(values)
    kinds = tuple(type(v) is int for v in vals)
    return ResidentArray([float(v) for v in vals]), kinds
def _through_buffer(values):
    """Pass one collective value buffer through its ResidentArray and read it back."""
    resident, kinds = _resident_of(values)
    return _restore(resident, kinds)


VERSION = "4.2.3"
SUCCESS = 0
ANY_SOURCE = -1
ANY_TAG = -1
PROC_NULL = -2
OPS = ("SUM", "MAX", "MIN", "PROD", "LAND", "LOR")
DATATYPES = {"MPI_INT": 4, "MPI_DOUBLE": 8, "MPI_CHAR": 1, "MPI_FLOAT": 4, "MPI_BYTE": 1}

class MPIError(Exception):
    def __init__(self, code, desc=""):
        super().__init__(desc or code); self.code = code; self.desc = desc or code

def _apply_op(op, a, b):
    if op == "SUM": return a + b
    if op == "PROD": return a * b
    if op == "MAX": return max(a, b)
    if op == "MIN": return min(a, b)
    if op == "LAND": return 1 if (a and b) else 0
    if op == "LOR": return 1 if (a or b) else 0
    raise MPIError("InvalidOp", op)

def _fold(op, values):
    values = list(values)
    if not values: raise MPIError("InvalidBuffer", "no values")
    acc = values[0]
    for v in values[1:]: acc = _apply_op(op, acc, v)
    return acc

class Status:
    def __init__(self, source, tag, count):
        self.source = _c(_w(source)); self.tag = _c(_w(tag)); self._count_w = _w(count)
    @property
    def _count(self): return _c(self._count_w)
    def count(self, datatype="MPI_BYTE"):
        if datatype not in DATATYPES: raise MPIError("InvalidDatatype", datatype)
        n, rem = divmod(self._count, DATATYPES[datatype])
        if rem: raise MPIError("InvalidCount", "byte count not a multiple of datatype size")
        return n
    def describe(self): return {"source": self.source, "tag": self.tag, "count": self._count}

class Request:
    def __init__(self, world, kind, payload=None, source=None, dest=None, tag=0):
        self._world = world; self.kind = kind; self._payload = payload
        self.source = _c(_w(source)) if source is not None else None
        self.dest = _c(_w(dest)) if dest is not None else None
        self.tag = _c(_w(tag)); self._done = False; self._result = None
    def test(self):
        if not self._done: self._world._complete(self)
        return self._done, self._result
    def wait(self):
        while not self._done: self._world._complete(self)
        return self._result

class Communicator:
    """A communicator: an ordered group of ranks in a world.

    Ranks stand only as WaveScalars; every judgement below reads them
    back from that form. No plain rank list is held.
    """
    _store = ResidentInstanceStore()
    def __init__(self, world, ranks, name="MPI_COMM_WORLD"):
        self._world = world; self.name = name
        self._rank_scalars = [_w(r) for r in ranks]
        Communicator._store.register("communicator", self)
    def _rank_values(self): return [_c(s) for s in self._rank_scalars]
    def size(self): return _c(_w(len(self._rank_scalars)))
    def rank(self, world_rank):
        target = _w(world_rank)
        for i, s in enumerate(self._rank_scalars):
            if s == target: return _c(_w(i))
        raise MPIError("InvalidRank", str(world_rank))
    def group(self): return self._rank_values()
    def dup(self, name=None):
        return Communicator(self._world, self._rank_values(), name or (self.name + "-dup"))
    def split(self, world_rank, color, key=0):
        return self._world._split(self, world_rank, color, key)
    def compare(self, other):
        mine = self._rank_values(); theirs = other._rank_values()
        if mine == theirs: return "IDENT"
        if sorted(mine) == sorted(theirs): return "CONGRUENT"
        if set(mine) & set(theirs): return "SIMILAR"
        return "UNEQUAL"
    def describe(self): return {"name": self.name, "size": self.size(), "ranks": self._rank_values()}

class MPIWorld:
    """One in-process MPI world of `nprocs` ranks (the miniature)."""
    def __init__(self, nprocs):
        if _c(_w(nprocs)) < 1: raise MPIError("InvalidSize", "world needs at least one rank")
        self.nprocs = _c(_w(nprocs))
        self.comm_world = Communicator(self, list(range(self.nprocs)))
        # Mailbox entries: (stamp, src WaveScalar, dst WaveScalar, tag WaveScalar,
        # payload ResidentArray, kinds). Order is the stamp order, compared
        # through the clock road; no plain counter and no plain payload list.
        self._clock = FieldClock()
        self._mailbox = []
        self._lock = FieldLock(clock=self._clock)
        self._split_registry = {}
        self._barrier_count = {}
    def mailbox_stamps(self): return [entry[0] for entry in self._mailbox]
    # --- communicator split bookkeeping ---
    def _split(self, comm, world_rank, color, key):
        wr = _c(_w(world_rank)); col = _c(_w(color)); k = _c(_w(key))
        keymap = self._split_registry.setdefault(id(comm), {})
        keymap[wr] = (col, k)
        if col < 0:
            return None  # MPI_UNDEFINED: this rank joins no new communicator
        members = [(kk, w) for w, (c, kk) in sorted(keymap.items()) if c == col]
        # only build once every rank of the parent comm has declared a colour
        if len(keymap) < comm.size(): return _PendingSplit(self, comm, wr, col)
        members.sort()
        return Communicator(self, [w for _, w in members], f"{comm.name}-split-{col}")
    def _split_key(self, comm_id, wr, color): return None
    # --- point to point ---
    def _enqueue(self, src, dst, data, tag):
        src_w = _w(src); dst_w = _w(dst); tag_w = _w(tag)
        if not (0 <= _c(src_w) < self.nprocs) or not (0 <= _c(dst_w) < self.nprocs): raise MPIError("InvalidRank", f"{src}->{dst}")
        if _c(tag_w) < 0: raise MPIError("InvalidTag", str(tag))
        resident, kinds = _resident_of(data)
        delivered = _restore(resident, kinds)
        with self._lock:
            stamp = self._clock.now()
            self._mailbox.append((stamp, src_w, dst_w, tag_w, resident, kinds))
            self._mailbox.sort(key=_cmp_to_key(lambda a, b: _clock_compare(a[0], b[0])))
            blob = deterministic_bytes(delivered); assert digest(blob) == rederive_digest(blob)
        return delivered
    def send(self, src, dst, data, tag=0, comm=None):
        self._enqueue(src, dst, data, tag); return SUCCESS
    def isend(self, src, dst, data, tag=0, comm=None):
        payload = self._enqueue(src, dst, data, tag)
        req = Request(self, "isend", payload, source=src, dest=dst, tag=tag); req._done = True; req._result = Status(src, tag, len(payload))
        return req
    def _find(self, dst, source, tag):
        dst_c = _c(_w(dst))
        for i, (stamp, s_w, d_w, t_w, resident, kinds) in enumerate(self._mailbox):
            if _c(d_w) != dst_c: continue
            if source != ANY_SOURCE and _c(s_w) != _c(_w(source)): continue
            if tag != ANY_TAG and _c(t_w) != _c(_w(tag)): continue
            return i
        return None
    def recv(self, dst, source=ANY_SOURCE, tag=ANY_TAG, comm=None):
        i = self._find(dst, source, tag)
        if i is None: raise MPIError("NoMessage", f"no message for rank {dst} from {source} tag {tag}")
        stamp, s_w, d_w, t_w, resident, kinds = self._mailbox.pop(i)
        payload = _restore(resident, kinds)
        return payload, Status(_c(s_w), _c(t_w), len(payload))
    def irecv(self, dst, source=ANY_SOURCE, tag=ANY_TAG, comm=None):
        req = Request(self, "irecv", None, source=source, dest=dst, tag=tag); return req
    def probe(self, dst, source=ANY_SOURCE, tag=ANY_TAG, comm=None):
        i = self._find(dst, source, tag)
        if i is None: return None
        stamp, s_w, d_w, t_w, resident, kinds = self._mailbox[i]
        return Status(_c(s_w), _c(t_w), len(_restore(resident, kinds)))
    def _complete(self, req):
        if req.kind == "irecv":
            data_status = None
            try: data_status = self.recv(req.dest, req.source, req.tag)
            except MPIError: data_status = None
            if data_status is not None:
                req._done = True; req._result = data_status
            else:
                req._done = True; req._result = ([], Status(PROC_NULL, req.tag, 0))
        else:
            req._done = True
    def pending_count(self): return len(self._mailbox)
    # --- collectives (values: one list per rank, in rank order) ---
    def _check_values(self, values, comm):
        comm = comm or self.comm_world
        if len(values) != comm.size(): raise MPIError("InvalidBuffer", "one value list per rank required")
        return comm
    def barrier(self, comm=None):
        comm = comm or self.comm_world
        self._barrier_count[id(comm)] = self._barrier_count.get(id(comm), 0) + 1
        return SUCCESS
    def barrier_count(self, comm=None):
        comm = comm or self.comm_world; return self._barrier_count.get(id(comm), 0)
    def bcast(self, values, root=0, comm=None):
        self._check_values(values, comm)
        if not (0 <= root < len(values)): raise MPIError("InvalidRoot", str(root))
        root_buf = _through_buffer(values[root])
        return [list(root_buf) for _ in values]
    def reduce(self, values, op, root=0, comm=None):
        self._check_values(values, comm)
        if op not in OPS: raise MPIError("InvalidOp", op)
        bufs = [_through_buffer(v) for v in values]
        width = len(bufs[0])
        if any(len(v) != width for v in bufs): raise MPIError("InvalidBuffer", "ragged values")
        folded = [_fold(op, [bufs[r][i] for r in range(len(bufs))]) for i in range(width)]
        return [folded if r == root else None for r in range(len(bufs))]
    def allreduce(self, values, op, comm=None):
        self._check_values(values, comm)
        if op not in OPS: raise MPIError("InvalidOp", op)
        bufs = [_through_buffer(v) for v in values]
        width = len(bufs[0])
        folded = [_fold(op, [bufs[r][i] for r in range(len(bufs))]) for i in range(width)]
        return [list(folded) for _ in bufs]
    def gather(self, values, root=0, comm=None):
        self._check_values(values, comm)
        bufs = [_through_buffer(v) for v in values]
        return [[list(v) for v in bufs] if r == root else None for r in range(len(bufs))]
    def allgather(self, values, comm=None):
        self._check_values(values, comm)
        bufs = [_through_buffer(v) for v in values]
        return [[list(v) for v in bufs] for _ in bufs]
    def scatter(self, values, root=0, comm=None):
        comm = self._check_values(values, comm)
        # values[root] holds one chunk per rank, concatenated per-rank lists given as list-of-lists at root slot
        chunks = values[root]
        if len(chunks) != comm.size(): raise MPIError("InvalidBuffer", "root must hold one chunk per rank")
        return [_through_buffer(chunks[r]) for r in range(comm.size())]
    def scan(self, values, op, comm=None):
        self._check_values(values, comm)
        if op not in OPS: raise MPIError("InvalidOp", op)
        bufs = [_through_buffer(v) for v in values]
        width = len(bufs[0]); out = []
        for r in range(len(bufs)):
            out.append([_fold(op, [bufs[k][i] for k in range(r + 1)]) for i in range(width)])
        return out
    def exscan(self, values, op, comm=None):
        self._check_values(values, comm)
        if op not in OPS: raise MPIError("InvalidOp", op)
        bufs = [_through_buffer(v) for v in values]
        width = len(bufs[0]); out = [None]
        for r in range(1, len(bufs)):
            out.append([_fold(op, [bufs[k][i] for k in range(r)]) for i in range(width)])
        return out

class _PendingSplit:
    """Returned while not every rank has declared its colour yet; the
    caller re-asks via world.split_result once all declarations land."""
    def __init__(self, world, comm, world_rank, color):
        self._world = world; self._comm = comm; self.world_rank = world_rank; self.color = color
    def resolve(self):
        keymap = self._world._split_registry[id(self._comm)]
        members = sorted((k, wr) for wr, (c, k) in keymap.items() if c == self.color)
        return Communicator(self._world, [wr for _, wr in members], f"{self._comm.name}-split-{self.color}")

def init_world(nprocs): return MPIWorld(nprocs)
