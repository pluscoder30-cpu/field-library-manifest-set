import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""Charm++ core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

The conversion is the documented chare/message/reduction surface in
field form — named exactly so. Roads applied (intake scan, P-002
entry 18: SIL-02 1179 sample hits, SIL-07 587, SIL-12 447):
SIL-07 value arrays (587) — message buffers are ResidentArrays in
the holographic store; SIL-04 — message ordering is carried by field
stamps (FieldStampQueue), not arrival timing; SIL-02 cache/expiry
(1179) — chares, array elements, group members and their lifetime
stand resident in the resident instance store; SIL-12 scalar values
(447) — loads, reduction values, send sequences and runtime totals
are WaveScalars; SIL-09 — the communication surface stands at the
guest-contract boundary: the C++ runtime's network layer and the
Charm++ compiler toolchain are the host's, named as the boundary,
never claimed converted.
"""
import itertools

from sil01_host_clock import FIELD_CLOCK_FINE
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar

REDUCERS = ("sum", "max", "min", "count", "product")

# SIL-09: the communication surface at the guest-contract boundary.
COMM_SPLIT = split_dependencies(
    ["charm-chare-core"],
    endpoints=[GuestContract("converse-network-layer", "guest contract"),
               GuestContract("charmplusplus-compiler-toolchain", "guest contract")])

class CharmError(Exception):
    pass

def _norm_payload(p):
    if isinstance(p, bytes):
        return p
    if isinstance(p, str):
        return p.encode()
    if isinstance(p, (bytearray, memoryview)):
        return bytes(p)
    raise CharmError(f"unsupported message payload type: {type(p).__name__}")

class Message:
    """An asynchronous message: its buffer is a ResidentArray (SIL-07)
    in the holographic store; the payload is its classical limit."""
    def __init__(self, payload=b"", value=None):
        raw = _norm_payload(payload)
        self._buffer = ResidentArray([float(b) for b in raw])
        self._value = WaveScalar(value) if value is not None else None
        self.sender = None
        self._seq = None
    @property
    def value(self):
        """The reduction value as its classical limit (SIL-12)."""
        if self._value is None:
            return None
        v = self._value.classical
        return int(v) if float(v).is_integer() else v
    @value.setter
    def value(self, v):
        self._value = None if v is None else WaveScalar(v)
    @property
    def payload(self):
        return bytes(int(v) for v in self._buffer.to_list())
    @property
    def size(self):
        return len(self._buffer)
    @property
    def seq(self):
        return None if self._seq is None else int(self._seq.classical)
    @seq.setter
    def seq(self, v):
        self._seq = None if v is None else WaveScalar(int(v))

def _reduce(reducer, values):
    if reducer == "sum":
        return sum(values)
    if reducer == "max":
        return max(values)
    if reducer == "min":
        return min(values)
    if reducer == "count":
        return len(values)
    if reducer == "product":
        out = 1
        for v in values:
            out *= v
        return out
    raise CharmError(f"unknown reducer: {reducer}")

class Element:
    """One chare / array element / group or nodegroup member, resident
    in the resident instance store (SIL-02); its load is a WaveScalar
    (SIL-12)."""
    def __init__(self, runtime, kind, index, pe, collection):
        self.runtime = runtime
        self.kind = kind
        self.index = index
        self.pe = pe
        self.collection = collection
        self.state = {}
        self.inbox = []
        self._load = WaveScalar(0)
        self.msgs_sent = 0
        self.msgs_received = 0
        self.migrations = 0
    @property
    def load(self):
        return float(self._load.classical)
    @load.setter
    def load(self, v):
        self._load = WaveScalar(float(v))

class _Envelope:
    __slots__ = ("dest", "entry", "msg")
    def __init__(self, dest, entry, msg):
        self.dest = dest; self.entry = entry; self.msg = msg

class ElementProxy:
    """A proxy: the only handle user code holds to an element."""
    def __init__(self, runtime, element):
        self._rt = runtime; self._el = element
    @property
    def kind(self): return self._el.kind
    @property
    def index(self): return self._el.index
    @property
    def pe(self): return self._el.pe
    def element(self): return self._el
    def send(self, entry, msg=b""):
        return self._rt._send(self._el, entry, msg, sender=None)
    def set_load(self, load):
        self._el.load = float(load); return self._el.load
    def contribute(self, value, reducer, callback, entry):
        self._rt._contribute(self._el, value, reducer, callback, entry)

class ChareProxy(ElementProxy):
    pass

class ArrayProxy:
    """A chare array: an index space of elements of one kind."""
    def __init__(self, runtime, kind, dims, elements):
        self._rt = runtime; self.kind = kind
        self.dims = tuple(dims); self._elements = elements
    @property
    def ndim(self): return len(self.dims)
    @property
    def size(self): return len(self._elements)
    def indices(self):
        return [tuple(idx) for idx in
                itertools.product(*[range(d) for d in self.dims])]
    def __getitem__(self, index):
        idx = index if isinstance(index, tuple) else (index,)
        if idx not in self._elements:
            raise CharmError(f"index {idx} outside array index space {self.dims}")
        return ElementProxy(self._rt, self._elements[idx])
    def element(self, index):
        return self[index].element()
    def broadcast(self, entry, msg=b""):
        seqs = []
        for idx in self.indices():
            seqs.append(self._rt._send(self._elements[idx], entry, msg, sender=None))
        return seqs

class GroupProxy:
    """A group (one element per PE) or nodegroup (one per node)."""
    def __init__(self, runtime, kind, elements, per):
        self._rt = runtime; self.kind = kind; self._elements = elements; self.per = per
    @property
    def size(self): return len(self._elements)
    def indices(self): return list(range(len(self._elements)))
    def __getitem__(self, i):
        if not (0 <= int(i) < len(self._elements)):
            raise CharmError(f"{self.per} index {i} outside group of {len(self._elements)}")
        return ElementProxy(self._rt, self._elements[int(i)])
    def element(self, i): return self[i].element()
    def broadcast(self, entry, msg=b""):
        return [self._rt._send(el, entry, msg, sender=None) for el in self._elements]

class CharmRuntime:
    """The documented Charm++ surface at its label, in field form.

    Message ordering is carried by field stamps (SIL-04): envelopes
    stand in a FieldStampQueue on the fine field clock and are handed
    out in stamp order. Runtime totals are WaveScalars (SIL-12)."""
    _store = ResidentInstanceStore()   # SIL-02: elements resident

    def __init__(self, num_pes=4, num_nodes=2):
        if int(num_pes) < 1: raise CharmError("num_pes must be >= 1")
        self.num_pes = int(num_pes); self.num_nodes = int(num_nodes)
        self._handlers = {}
        self._queue = FieldStampQueue(clock=FIELD_CLOCK_FINE)  # SIL-04
        self._seq = WaveScalar(0)
        self._total_messages = WaveScalar(0)
        self._total_bytes = WaveScalar(0)
        self.delivery_log = []
        self.migration_log = []
        self._collections = {}
        self._reductions = {}
        self._next_collection = 0

    @property
    def total_messages(self):
        return int(self._total_messages.classical)
    @property
    def total_bytes(self):
        return int(self._total_bytes.classical)

    # --- registration and creation ---
    def register_entry(self, kind, entry, fn):
        self._handlers[(kind, entry)] = fn

    def _new_collection(self, kind, elements):
        cid = self._next_collection; self._next_collection += 1
        self._collections[cid] = {"kind": kind, "elements": list(elements)}
        for el in elements:
            el.collection = cid
            CharmRuntime._store.register(kind, el)   # SIL-02 resident lifetime
        return cid

    def create_chare(self, kind):
        el = Element(self, kind, None, 0, None)
        self._new_collection(kind, [el])
        return ChareProxy(self, el)

    def create_array(self, kind, dims):
        dims = (dims,) if isinstance(dims, int) else tuple(dims)
        if not dims or any(int(d) < 1 for d in dims):
            raise CharmError(f"bad array dimensions: {dims}")
        elements = {}
        for n, idx in enumerate(itertools.product(*[range(int(d)) for d in dims])):
            elements[tuple(idx)] = Element(self, kind, tuple(idx), n % self.num_pes, None)
        self._new_collection(kind, elements.values())
        return ArrayProxy(self, kind, tuple(int(d) for d in dims), elements)

    def create_group(self, kind):
        els = [Element(self, kind, i, i, None) for i in range(self.num_pes)]
        self._new_collection(kind, els)
        return GroupProxy(self, kind, els, "pe")

    def create_nodegroup(self, kind):
        els = [Element(self, kind, i, i % self.num_pes, None) for i in range(self.num_nodes)]
        self._new_collection(kind, els)
        return GroupProxy(self, kind, els, "node")

    # --- asynchronous message / entry-method surface ---
    def _send(self, dest, entry, msg, sender):
        m = msg if isinstance(msg, Message) else Message(msg)
        seq = int(self._seq.classical)
        m.seq = seq; self._seq = WaveScalar(seq + 1)
        m.sender = sender
        self._queue.put(_Envelope(dest, entry, m))   # SIL-04 field stamp
        self._total_messages = WaveScalar(self.total_messages + 1)
        self._total_bytes = WaveScalar(self.total_bytes + m.size)
        return seq

    def pending(self):
        return len(self._queue)

    def run_until_idle(self):
        delivered = 0
        while len(self._queue):
            env = self._queue.get()
            el = env.dest; el.msgs_received += 1
            value = env.msg.value
            self.delivery_log.append((el.kind, el.index, env.entry, env.msg.payload, value))
            fn = self._handlers.get((el.kind, env.entry))
            if fn is not None:
                fn(el, env.msg)
            else:
                el.inbox.append((env.entry, env.msg.payload, value))
            delivered += 1
        return delivered

    # --- reduction surface ---
    def _contribute(self, element, value, reducer, callback, entry):
        if reducer not in REDUCERS:
            raise CharmError(f"unknown reducer: {reducer}")
        coll = self._collections[element.collection]
        cb_el = callback.element()
        key = (element.collection, reducer, cb_el.kind, cb_el.index, entry)
        slot = self._reductions.get(key)
        if slot is None:
            slot = {"values": {}, "expected": len(coll["elements"]),
                    "reducer": reducer, "callback": cb_el, "entry": entry}
            self._reductions[key] = slot
        if element.index in slot["values"]:
            raise CharmError("duplicate contribution from one element in one reduction")
        slot["values"][element.index] = WaveScalar(value)   # SIL-12
        if len(slot["values"]) == slot["expected"]:
            reduced = _reduce(reducer, [v.classical for v in slot["values"].values()])
            del self._reductions[key]
            msg = Message(b"", value=reduced)
            self._send(cb_el, entry, msg, sender=(element.kind, element.index))

    def pending_reductions(self):
        return len(self._reductions)

    # --- load-balancing bookkeeping surface ---
    def lb_stats(self):
        rows = []
        for cid in sorted(self._collections):
            for el in self._collections[cid]["elements"]:
                rows.append({"kind": el.kind, "index": el.index, "pe": el.pe,
                             "load": el.load, "msgs_received": el.msgs_received,
                             "migrations": el.migrations})
        return rows

    def pe_loads(self):
        totals = {pe: 0.0 for pe in range(self.num_pes)}
        for row in self.lb_stats():
            totals[row["pe"]] += row["load"]
        return totals

    def plan_migration(self, threshold):
        """Bookkeeping only: elements over threshold are planned onto
        the least-loaded other PE, heaviest first."""
        totals = self.pe_loads()
        plan = []
        heavy = [r for r in self.lb_stats() if r["load"] > threshold]
        heavy.sort(key=lambda r: (-r["load"], str(r["index"])))
        for row in heavy:
            target = min((pe for pe in range(self.num_pes) if pe != row["pe"]),
                         key=lambda pe: (totals[pe], pe), default=row["pe"])
            plan.append({"kind": row["kind"], "index": row["index"],
                         "from_pe": row["pe"], "to_pe": target, "load": row["load"]})
            totals[row["pe"]] -= row["load"]; totals[target] += row["load"]
        return plan

    def apply_migration(self, plan):
        applied = []
        for step in plan:
            for cid in sorted(self._collections):
                for el in self._collections[cid]["elements"]:
                    if el.kind == step["kind"] and el.index == step["index"] and el.pe == step["from_pe"]:
                        el.pe = step["to_pe"]; el.migrations += 1
                        rec = dict(step); self.migration_log.append(rec); applied.append(rec)
        return applied
