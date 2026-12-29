"""inter-process-communication — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN."""

import sys as _sys
from pathlib import Path as _P
_r = _P(__file__).resolve().parents[3] / "board-000" / "roads"
if str(_r) not in _sys.path: _sys.path.insert(0, str(_r))

from sil04_thread_lock import FieldStampQueue, FieldLock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

# Resident row forms. A message row is four wide: handle, field stamp,
# value kind, numeric value. A segment cell row is three wide: cell
# number (1-based), value kind, numeric value. Value kinds: 1 = int,
# 2 = float, 3 = guest carriage (non-numeric, carried by handle/cell
# and never judged), 4 = empty segment cell.
_MSG_ROW = 4
_CELL_ROW = 3
_KIND_INT, _KIND_FLOAT, _KIND_GUEST, _KIND_EMPTY = 1, 2, 3, 4


def _encode(value):
    """Enter a value into the field form: numerics as WaveScalars.

    Returns (kind, numeric reading). Non-numeric values return the
    guest kind and no numeric reading; they ride guest carriage keyed
    by the handle the resident form produces, and no judgement is
    ever made from that carriage.
    """
    if isinstance(value, bool):
        return _KIND_GUEST, 0.0
    if isinstance(value, int):
        return _KIND_INT, WaveScalar(float(value)).classical
    if isinstance(value, float):
        return _KIND_FLOAT, WaveScalar(value).classical
    return _KIND_GUEST, 0.0


def _decode(kind, numeric):
    """Read a value back out of the resident form through WaveScalar."""
    if kind == _KIND_INT:
        return int(WaveScalar(numeric).classical)
    if kind == _KIND_FLOAT:
        return WaveScalar(numeric).classical
    return None  # guest / empty kinds are resolved by the caller


class _ResidentMessageStore:
    """Messages held resident: payload rows in a ResidentArray in the
    holographic store, handed out in field-stamp order.

    The FieldStampQueue carries only the message handles, in stamp
    order; the payload itself enters the resident store on send and
    is read back from the resident store on receive. Size, emptiness
    and fullness are judged from the resident rows, never from a
    plain-value shadow.
    """

    def __init__(self):
        self._q = FieldStampQueue()
        self._resident = ResidentArray([])
        self._guest = {}
        self._next_handle = 1

    def _rows(self):
        flat = self._resident.to_list()
        return [flat[i:i + _MSG_ROW] for i in range(0, len(flat), _MSG_ROW)]

    def _sync(self, rows):
        self._resident = ResidentArray([v for row in rows for v in row])

    def __len__(self):
        return len(self._resident) // _MSG_ROW

    def put(self, msg):
        handle = self._next_handle
        self._next_handle += 1
        kind, numeric = _encode(msg)
        if kind == _KIND_GUEST:
            self._guest[handle] = msg
            numeric = WaveScalar(float(handle)).classical
        stamp = self._q.put(handle)
        rows = self._rows()
        rows.append([WaveScalar(float(handle)).classical, stamp,
                     float(kind), numeric])
        self._sync(rows)
        return stamp

    def get(self):
        if len(self) == 0:
            raise IndexError("recv from an empty MessageQueue")
        handle = self._q.get()
        rows = self._rows()
        for i, row in enumerate(rows):
            if int(row[0]) == handle:
                kind, numeric = int(row[2]), row[3]
                del rows[i]
                self._sync(rows)
                if kind == _KIND_GUEST:
                    return self._guest.pop(handle)
                return _decode(kind, numeric)
        raise IndexError("resident store holds no row for the stamped handle")


class MessageQueue:
    """Messages pass through the resident store, in field-stamp order."""
    def __init__(self, name, maxsize=0):
        self.name = name; self.maxsize = maxsize
        self._store = _ResidentMessageStore()
    def send(self, msg):
        if self.maxsize and len(self._store) >= self.maxsize:
            raise OverflowError("queue full")
        return self._store.put(msg)
    def recv(self): return self._store.get()
    def size(self): return len(self._store)
    def empty(self): return len(self._store) == 0


class Pipe:
    """Pipe data passes through the resident store, in field-stamp order."""
    def __init__(self):
        self._store = _ResidentMessageStore(); self.closed = False
    def write(self, data):
        if self.closed: raise ValueError("pipe closed")
        return self._store.put(data)
    def read(self): return self._store.get()
    def close(self): self.closed = True
    def __len__(self): return len(self._store)


class _ResidentSegment:
    """One named segment's cells, held resident in the holographic store.

    Cells are rows in a ResidentArray, re-synced on every write under
    the FieldLock and read back from the resident form on every read.
    Non-numeric cell values ride guest carriage keyed by cell number,
    produced by the resident row; no judgement is made from it.
    """

    def __init__(self, size):
        self._lock = FieldLock()
        self._guest = {}
        rows = [[float(i + 1), float(_KIND_EMPTY), float(i + 1)]
                for i in range(size)]
        self._resident = ResidentArray([v for row in rows for v in row])

    def _rows(self):
        flat = self._resident.to_list()
        return [flat[i:i + _CELL_ROW] for i in range(0, len(flat), _CELL_ROW)]

    def _sync(self, rows):
        self._resident = ResidentArray([v for row in rows for v in row])

    def __len__(self):
        return len(self._resident) // _CELL_ROW

    def _cell_index(self, idx):
        n = len(self)
        i = idx + n if idx < 0 else idx
        if i < 0 or i >= n:
            raise IndexError("segment cell index out of range")
        return i

    def write(self, idx, value):
        with self._lock:
            i = self._cell_index(idx)
            kind, numeric = _encode(value)
            if kind == _KIND_GUEST:
                self._guest[i] = value
                numeric = WaveScalar(float(i + 1)).classical
            else:
                self._guest.pop(i, None)
            rows = self._rows()
            rows[i] = [float(i + 1), float(kind), numeric]
            self._sync(rows)

    def read(self, idx):
        i = self._cell_index(idx)
        row = self._rows()[i]
        kind, numeric = int(row[1]), row[2]
        if kind == _KIND_EMPTY:
            return None
        if kind == _KIND_GUEST:
            return self._guest.get(i)
        return _decode(kind, numeric)


class SharedSegment:
    """A named segment held resident in the holographic store: processes
    attach by name and read/write its resident cells."""
    _registry = {}
    def __init__(self, name, size=8):
        if name in SharedSegment._registry:
            self._seg = SharedSegment._registry[name]
        else:
            self._seg = _ResidentSegment(size)
            SharedSegment._registry[name] = self._seg
        self.name = name
    def write(self, idx, value): self._seg.write(idx, value)
    def read(self, idx): return self._seg.read(idx)
    def __len__(self): return len(self._seg)


class Channel:
    def __init__(self): self._subs = {}
    def subscribe(self, topic, queue): self._subs.setdefault(topic, []).append(queue)
    def publish(self, topic, msg):
        n = 0
        for q in self._subs.get(topic, []): q.send(msg); n += 1
        return n
