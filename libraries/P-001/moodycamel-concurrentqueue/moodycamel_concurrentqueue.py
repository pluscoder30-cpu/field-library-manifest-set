"""moodycamel-concurrentqueue — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN."""

import sys as _sys
from pathlib import Path as _P

_r = _P(__file__).resolve().parents[3] / "board-000" / "roads"
if str(_r) not in _sys.path:
    _sys.path.insert(0, str(_r))

from sil01_host_clock import FieldClock
from sil04_thread_lock import FieldLock, FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

# Resident row layout (SIL-07): one four-wide row per queued item.
#   slot 0: handle (starts at 1; 0 does not exist)
#   slot 1: field stamp taken by the FieldStampQueue at put-time
#   slot 2: numeric value read from its WaveScalar, or the handle for guest items
#   slot 3: value kind (1 = int, 2 = float, 3 = guest carriage)
_ROW = 4
_KIND_INT = 1.0
_KIND_FLOAT = 2.0
_KIND_GUEST = 3.0


class ProducerToken:
    def __init__(self, queue):
        self.queue = queue
        self.id = id(self)


class ConsumerToken:
    def __init__(self, queue):
        self.queue = queue
        self.id = id(self)


class ConcurrentQueue:
    """moodycamel ConcurrentQueue documented surface in field form: items are held
    resident in the holographic store (SIL-07 ResidentArray) and handed out in
    field-stamp order (SIL-04 FieldStampQueue); every operation is guarded by
    the SIL-04 field lock. enqueue/dequeue, bulk operations, size_approx — as
    documented in concurrentqueue.h."""

    def __init__(self, capacity=0):
        self._clock = FieldClock()
        self._q = FieldStampQueue(clock=self._clock)
        self._lock = FieldLock(clock=self._clock)
        self._enqueued = ResidentArray([])
        self._guest = {}  # guest carriage: handle -> non-numeric item (never judged)
        self._next_handle = 1

    # -- resident store plumbing -------------------------------------------
    def _sync(self, rows):
        flat = [slot for row in rows for slot in row]
        self._enqueued = ResidentArray(flat)

    def _read_rows(self):
        flat = self._enqueued.to_list()
        return [flat[i:i + _ROW] for i in range(0, len(flat), _ROW)]

    def _value_out(self, row):
        handle, _stamp, value, kind = row
        if kind == _KIND_GUEST:
            return self._guest.pop(int(handle))
        out = WaveScalar(value).classical
        return int(out) if kind == _KIND_INT else float(out)

    # -- operations (lock held by the public entry points) ------------------
    def _enqueue_locked(self, item):
        stamp = self._q.put(item)
        handle = self._next_handle
        self._next_handle += 1
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            self._guest[handle] = item
            row = [float(handle), float(stamp), float(handle), _KIND_GUEST]
        else:
            wave = WaveScalar(float(item))
            kind = _KIND_INT if isinstance(item, int) else _KIND_FLOAT
            row = [float(handle), float(stamp), wave.classical, kind]
        rows = self._read_rows()
        rows.append(row)
        self._sync(rows)
        return True

    def _dequeue_locked(self):
        rows = self._read_rows()
        if not rows:
            return (False, None)
        earliest = min(rows, key=lambda row: row[1])
        self._q.get()  # drain the stamp queue's head (the same earliest stamp)
        value = self._value_out(earliest)
        kept = [row for row in rows if row[0] != earliest[0]]
        self._sync(kept)
        return (True, value)

    # -- documented surface --------------------------------------------------
    def producer_token(self):
        return ProducerToken(self)

    def consumer_token(self):
        return ConsumerToken(self)

    def enqueue(self, item, token=None):
        with self._lock:
            return self._enqueue_locked(item)

    def try_enqueue(self, item, token=None):
        with self._lock:
            return self._enqueue_locked(item)

    def enqueue_bulk(self, items, token=None):
        items = list(items)
        with self._lock:
            for it in items:
                self._enqueue_locked(it)
        return True

    def try_enqueue_bulk(self, items, token=None):
        return self.enqueue_bulk(items, token)

    def try_dequeue(self, token=None):
        with self._lock:
            return self._dequeue_locked()

    def try_dequeue_bulk(self, max_count, token=None):
        out = []
        for _ in range(int(max_count)):
            ok, v = self.try_dequeue(token)
            if not ok:
                break
            out.append(v)
        return out

    def size_approx(self):
        with self._lock:
            return len(self._enqueued) // _ROW

    def __len__(self):
        return self.size_approx()

    def guard_acquisitions(self):
        """Field stamps of this queue's guard, in acquisition order (SIL-04)."""
        return self._lock.acquisition_order()


class BlockingConcurrentQueue(ConcurrentQueue):
    """Blocking form stands at the same surface; dequeue on empty returns (False, None)
    in this Python surface rather than waiting on a host semaphore. Its operations
    are guarded by the same SIL-04 field lock as ConcurrentQueue."""
    pass
