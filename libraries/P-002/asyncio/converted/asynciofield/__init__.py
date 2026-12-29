
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""asyncio core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic
RAM (the holographic store); the code is the processor; Chris's physics
and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab.
Windows and Linux, one codebase (pathlib only).

This is the real asyncio surface named in the record, rewritten in field
form: the event loop (call_soon / call_later / call_at scheduling,
run_until_complete bookkeeping), Task/Future lifecycle (creation,
cancellation, done callbacks, result/exception), the synchronization
surface (Lock / Event / Semaphore / Queue), timeouts (timeout /
timeout_at), and the gather / wait / shield combinators.

Roads applied (intake scan, P-002 §16: SIL-04 465, SIL-07 439,
SIL-12 416 sample hits over the CPython tree):
  SIL-07 — the loop's ready queue and timer dues are ResidentArrays in
           the holographic store: the ready ResidentArray holds the
           field stamp of each ready handle, the timer ResidentArray
           holds one (timer id, due) row per live timer, and both are
           read back for every ordering and expiry judgement;
  SIL-04 — ready-queue ordering is carried by the field stamps held
           in that resident array, never by host arrival timing;
  SIL-01 — the host monotonic clock is replaced by the field clock:
           call_later / call_at delays are re-based on it, and the
           loop's logical time is stepped on that clock;
  SIL-03 — sleeps are internal timing, re-based on the field clock as
           FieldDeadlines counted in fine field steps;
  SIL-02 — task lifetime is registered in a ResidentInstanceStore:
           the store holds the registration, never the task's life;
  SIL-12 — loop times, timer dues and delays are WaveScalars
           (phi / phi^-1 in motion; the classical limit is what the
           documented surface reads).

Boundary, named exactly: the CPython interpreter and its C accelerator
modules are the host's and stand as the boundary; the rest of the
CPython tree is not converted by this entry.
"""
import collections as _collections

from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE
from sil02_cache_expiry import ResidentInstanceStore
from sil03_sleep_pacing import FieldDeadline, field_wait_steps
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

class CancelledError(BaseException):
    """asyncio.CancelledError at its documented surface: a BaseException,
    so `except Exception` never swallows a cancellation."""


TimeoutError = TimeoutError


class InvalidStateError(Exception):
    pass

_state = {"loop": None, "task": None}


def _running_loop():
    loop = _state["loop"]
    if loop is None:
        raise RuntimeError("no running event loop in this context")
    return loop


def _current_task():
    return _state["task"]


# ---------------------------------------------------------------- handles
class Handle:
    __slots__ = ("_cb", "_args", "_cancelled", "field_stamp")

    def __init__(self, cb, args, stamp):
        self._cb, self._args = cb, args
        self._cancelled = False
        self.field_stamp = stamp

    def cancel(self):
        self._cancelled = True

    def cancelled(self):
        return self._cancelled

    def _run(self):
        if not self._cancelled:
            self._cb(*self._args)


class TimerHandle(Handle):
    __slots__ = ("_when", "_loop", "_timer_id")

    def __init__(self, when, cb, args, stamp, loop=None, timer_id=None):
        super().__init__(cb, args, stamp)
        self._when = when  # WaveScalar due (SIL-12)
        self._loop = loop
        self._timer_id = timer_id

    def when(self):
        return self._when.classical

    def cancel(self):
        super().cancel()
        if self._loop is not None and self._timer_id is not None:
            self._loop._discard_timer(self._timer_id)


# ----------------------------------------------------------------- future
class Future:
    """asyncio.Future at its documented surface, in field form."""

    def __init__(self, loop=None):
        self._loop = loop or _state["loop"]
        self._done = False
        self._cancelled = False
        self._result = None
        self._exception = None
        self._callbacks = []

    def __await__(self):
        if not self._done:
            yield self
        if self._cancelled:
            raise CancelledError
        if self._exception is not None:
            raise self._exception
        return self._result

    __iter__ = __await__

    def done(self):
        return self._done

    def cancelled(self):
        return self._cancelled

    def result(self):
        if self._cancelled:
            raise CancelledError
        if not self._done:
            raise InvalidStateError("Result is not ready.")
        if self._exception is not None:
            raise self._exception
        return self._result

    def exception(self):
        if self._cancelled:
            raise CancelledError
        if not self._done:
            raise InvalidStateError("Exception is not set.")
        return self._exception

    def set_result(self, result):
        if self._done:
            raise InvalidStateError("future already done")
        self._result = result
        self._finish()

    def set_exception(self, exception):
        if self._done:
            raise InvalidStateError("future already done")
        self._exception = exception
        self._finish()

    def cancel(self):
        if self._done:
            return False
        self._cancelled = True
        self._finish()
        return True

    def _finish(self):
        self._done = True
        callbacks, self._callbacks = self._callbacks, []
        if self._loop is not None:
            for cb in callbacks:
                self._loop.call_soon(cb, self)
        else:
            for cb in callbacks:
                cb(self)

    def add_done_callback(self, cb):
        if self._done:
            if self._loop is not None:
                self._loop.call_soon(cb, self)
            else:
                cb(self)
        else:
            self._callbacks.append(cb)

    def remove_done_callback(self, cb):
        try:
            self._callbacks.remove(cb)
            return 1
        except ValueError:
            return 0


def _ensure_future(aw, loop):
    if isinstance(aw, Future):
        return aw
    if hasattr(aw, "__await__") or _is_coro(aw):
        return loop.create_task(aw)
    raise TypeError(f"an asyncio.Future, a coroutine or an awaitable is required, got {aw!r}")


def _is_coro(obj):
    return hasattr(obj, "send") and hasattr(obj, "throw")


# ------------------------------------------------------------------- task
class Task(Future):
    """asyncio.Task at its documented surface, in field form.

    Lifetime (SIL-02): registered in the loop's ResidentInstanceStore on
    creation; the store holds the registration, never the task's life.
    """

    def __init__(self, coro, loop):
        super().__init__(loop=loop)
        if not _is_coro(coro):
            raise TypeError("a coroutine is required")
        self._coro = coro
        self._waiting = None
        self._cancel_requested = False
        self._mode = ("send", None)
        loop._task_store.register("task", self)  # SIL-02 registration
        loop.call_soon(self._step)

    def cancel(self):
        if self.done():
            return False
        self._cancel_requested = True
        if self._waiting is not None and not self._waiting.done():
            self._waiting.cancel()  # wake fires _step, which throws in
        elif self._waiting is None:
            self._loop.call_soon(self._step)
        return True

    def _wake(self, fut):
        self._waiting = None
        if self._cancel_requested or fut.cancelled():
            self._mode = ("throw", CancelledError())
        elif fut.exception() is not None:
            self._mode = ("throw", fut.exception())
        else:
            self._mode = ("send", fut.result())
        self._loop.call_soon(self._step)

    def _step(self):
        if self.done():
            return
        loop = self._loop
        prev_loop, prev_task = _state["loop"], _state["task"]
        _state["loop"], _state["task"] = loop, self
        try:
            if self._cancel_requested:
                self._cancel_requested = False
                yielded = self._coro.throw(CancelledError)
            elif self._mode[0] == "throw":
                yielded = self._coro.throw(self._mode[1])
            else:
                yielded = self._coro.send(self._mode[1])
        except StopIteration as stop:
            self._mode = ("send", None)
            if not self.done():
                super().set_result(stop.value)
            return
        except CancelledError:
            self._mode = ("send", None)
            Future.cancel(self)
            return
        except BaseException as exc:  # noqa: BLE001 - task surface
            self._mode = ("send", None)
            if not self.done():
                super().set_exception(exc)
            return
        finally:
            _state["loop"], _state["task"] = prev_loop, prev_task
        self._mode = ("send", None)
        if self.done():
            return
        if isinstance(yielded, Future):
            if yielded.done():
                self._wake(yielded)
            else:
                self._waiting = yielded
                yielded.add_done_callback(self._wake)
        else:
            # await on None / a bare yield: reschedule on the ready queue
            loop.call_soon(self._step)


# ------------------------------------------------------------------- loop
class Loop:
    """asyncio event loop at its documented core surface, in field form."""

    def __init__(self):
        self._clock = FieldClock()               # SIL-01 field clock
        self._fine = FIELD_CLOCK_FINE
        self._time = WaveScalar(0.0)             # SIL-12 loop time
        # SIL-07/SIL-04: the ready queue IS this ResidentArray — it holds
        # the field stamp of each ready handle, in stamp order; handles
        # themselves are guest carriage in _ready_handles, keyed by the
        # stamp the resident array carries, and no judgement is made
        # from that carriage.
        self._ready_stamps = ResidentArray([])   # SIL-07 resident ready queue
        self._ready_handles = {}                 # guest carriage: stamp -> Handle
        # SIL-07: the timer table IS this ResidentArray — one two-wide
        # row (timer id, due) per live timer; TimerHandles are guest
        # carriage in _timer_handles, keyed by the id the resident row
        # carries, and selection/expiry read only the resident rows.
        self._timer_dues = ResidentArray([])     # SIL-07 resident dues
        self._timer_handles = {}                 # guest carriage: id -> TimerHandle
        self._timer_seq = 0                      # id allocation only; judges nothing
        self._task_store = ResidentInstanceStore()  # SIL-02 task lifetime
        self._closed = False

    # -- time (SIL-01: re-based on the field clock; SIL-12 scalar) --
    def time(self):
        return self._time.classical

    def field_stamp(self):
        return self._clock.now()

    # -- scheduling --
    def call_soon(self, cb, *args):
        stamp = self._fine.now()                 # SIL-04 field stamp
        handle = Handle(cb, args, stamp)
        self._ready_handles[stamp] = handle      # guest carriage
        # the stamp enters the resident ready queue; ordering is read
        # back from this array in run_until_complete
        self._ready_stamps = ResidentArray(
            self._ready_stamps.to_list() + [stamp])
        return handle

    def call_at(self, when, cb, *args):
        due = WaveScalar(float(when))            # SIL-12
        self._timer_seq += 1
        timer_id = self._timer_seq
        handle = TimerHandle(due, cb, args, self._fine.now(),
                             loop=self, timer_id=timer_id)
        self._timer_handles[timer_id] = handle   # guest carriage
        rows = self._read_timer_rows()
        rows.append((timer_id, due.classical))   # due enters the resident table
        self._sync_timer_dues(rows)
        return handle

    def call_later(self, delay, cb, *args):
        # SIL-01: the delay is re-based on the field-clock loop time.
        return self.call_at(self.time() + float(delay), cb, *args)

    def _sync_timer_dues(self, rows):
        flat = []
        for timer_id, due in rows:
            flat.extend((float(timer_id), float(due)))
        self._timer_dues = ResidentArray(flat)

    def _read_timer_rows(self):
        vals = self._timer_dues.to_list()       # read back from the resident table
        return [(int(vals[i]), vals[i + 1]) for i in range(0, len(vals) - 1, 2)]

    def _discard_timer(self, timer_id):
        if timer_id not in self._timer_handles:
            return
        del self._timer_handles[timer_id]
        self._sync_timer_dues(
            [row for row in self._read_timer_rows() if row[0] != timer_id])

    # -- futures / tasks --
    def create_future(self):
        return Future(loop=self)

    def create_task(self, coro):
        return Task(coro, self)

    # -- running --
    def run_until_complete(self, target):
        if self._closed:
            raise RuntimeError("Event loop is closed.")
        if isinstance(target, Future):
            main = target
            if main._loop is None:
                main._loop = self
        else:
            main = self.create_task(target)
        prev_loop = _state["loop"]
        _state["loop"] = self
        try:
            while not main.done():
                if len(self._ready_stamps):
                    # ordering read back from the resident ready queue:
                    # the smallest field stamp it carries goes first
                    stamps = self._ready_stamps.to_list()
                    stamp = min(stamps)
                    handle = self._ready_handles.pop(stamp)
                    self._ready_stamps = ResidentArray(
                        [s for s in stamps if s != stamp])
                    handle._run()
                    continue
                rows = self._read_timer_rows()   # dues read from the resident table
                if rows:
                    nxt = min(due for _tid, due in rows)
                    if nxt > self.time():
                        self._time = WaveScalar(nxt)   # SIL-12 advance
                    # expiry judged on the resident dues against the
                    # loop's WaveScalar time, read through time()
                    due_ids = [tid for tid, due in rows
                               if due <= self.time()]
                    due_handles = [self._timer_handles[tid] for tid in due_ids]
                    for tid in due_ids:
                        self._discard_timer(tid)
                    for t in due_handles:
                        if not t.cancelled():
                            self.call_soon(t._cb, *t._args)
                    continue
                raise RuntimeError(
                    "run_until_complete: no ready callbacks and no timers "
                    "remain while the target is not done (deadlock)")
        finally:
            _state["loop"] = prev_loop
        return main.result()

    def close(self):
        self._closed = True

    def is_closed(self):
        return self._closed


def new_event_loop():
    return Loop()


def get_event_loop():
    loop = _state["loop"]
    return loop if loop is not None else new_event_loop()


# ------------------------------------------------------------------ sleep
async def _sleep_coro(delay, result=None):
    return await sleep(delay, result)


def sleep(delay, result=None):
    """asyncio.sleep — SIL-03: internal timing re-based on the field clock.

    The wait is a FieldDeadline on the fine field clock. Its wake
    timer stands in the loop's resident timer table, and at the wake
    the deadline's own expired() reading is taken — the fine field
    clock stepped through the wait's span — and the future is
    completed only on that judgement. Host seconds judge nothing.
    """
    loop = _running_loop()
    fut = loop.create_future()
    if delay is not None and float(delay) <= 0:
        loop.call_soon(lambda: None if fut.done() else fut.set_result(result))
        return fut
    deadline = FieldDeadline(float(delay))
    fut.field_deadline = deadline  # the SIL-03 deadline riding the future
    steps = field_wait_steps(float(delay))

    def _wake():
        if fut.done():
            return
        # SIL-03 judgement, read: the fine field clock is stepped
        # through the wait's span and the wake fires only on the
        # deadline's own expired() reading.
        judged = False
        for _ in range(steps + 2):
            if deadline.expired():
                judged = True
                break
        if judged:
            fut.set_result(result)

    loop.call_later(float(delay), _wake)
    return fut


from sil01_host_clock import PHI_INV12 as _PHI_INV12  # fine step floor unit
PHI_STEP_FLOOR = _PHI_INV12


# ------------------------------------------------------- synchronization
class Lock:
    """asyncio.Lock at its documented surface, in field form.

    Waiters are Futures held as guest carriage in a FIFO deque; the
    lock's own state is the held flag the surface names.
    """

    def __init__(self):
        self._locked = False
        self._waiters = _collections.deque()

    def locked(self):
        return self._locked

    async def acquire(self):
        if not self._locked and not self._waiters:
            self._locked = True
            return True
        loop = _running_loop()
        fut = loop.create_future()
        self._waiters.append(fut)
        try:
            await fut
        except CancelledError:
            if not fut.cancelled():
                # ownership was handed to us as the cancel landed
                self._wake_up_first()
            raise
        self._locked = True
        return True

    def release(self):
        if not self._locked:
            raise RuntimeError("Lock is not acquired.")
        self._locked = False
        self._wake_up_first()

    def _wake_up_first(self):
        while self._waiters:
            fut = self._waiters.popleft()
            if not fut.done():
                fut.set_result(True)
                return

    async def __aenter__(self):
        await self.acquire()
        return self

    async def __aexit__(self, *exc):
        self.release()
        return False


class Event:
    """asyncio.Event at its documented surface, in field form."""

    def __init__(self):
        self._flag = False
        self._waiters = []

    def is_set(self):
        return self._flag

    def set(self):
        self._flag = True
        waiters, self._waiters = self._waiters, []
        for fut in waiters:
            if not fut.done():
                fut.set_result(True)

    def clear(self):
        self._flag = False

    async def wait(self):
        if self._flag:
            return True
        loop = _running_loop()
        fut = loop.create_future()
        self._waiters.append(fut)
        try:
            await fut
        except CancelledError:
            if fut in self._waiters:
                self._waiters.remove(fut)
            raise
        return True


class Semaphore:
    """asyncio.Semaphore — permits as WaveScalars (SIL-12), FIFO waiters."""

    def __init__(self, value=1):
        if int(value) < 0:
            raise ValueError("Semaphore initial value must be >= 0")
        self._value = WaveScalar(float(value))
        self._waiters = _collections.deque()

    def locked(self):
        return self._value.classical == 0

    async def acquire(self):
        while self._value.classical <= 0 or self._waiters:
            loop = _running_loop()
            fut = loop.create_future()
            self._waiters.append(fut)
            try:
                await fut
            except CancelledError:
                if fut in self._waiters:
                    self._waiters.remove(fut)
                raise
            break
        if self._waiters and self._waiters[0] is not None:
            pass
        self._value = WaveScalar(self._value.classical - 1)
        return True

    def release(self):
        self._value = WaveScalar(self._value.classical + 1)
        while self._waiters:
            fut = self._waiters.popleft()
            if not fut.done():
                fut.set_result(True)
                return

    async def __aenter__(self):
        await self.acquire()
        return self

    async def __aexit__(self, *exc):
        self.release()
        return False


class QueueEmpty(Exception):
    pass


class QueueFull(Exception):
    pass


class Queue:
    """asyncio.Queue at its documented surface, in field form.

    Items ride a ResidentArray in the holographic store (SIL-07): the
    array holds one item id per queued item, in queue order, and
    qsize/empty/full and every get are read back from it. The items
    themselves are guest carriage in _items, keyed by the id the
    resident array carries; no judgement is made from that carriage.
    Getter/putter waiters are Futures held as guest carriage in FIFO
    deques. The unfinished count is a WaveScalar (SIL-12).
    """

    def __init__(self, maxsize=0):
        self._maxsize = int(maxsize)
        self._queue_ids = ResidentArray([])      # SIL-07 resident item ids
        self._items = {}                         # guest carriage: id -> item
        self._item_seq = 0                       # id allocation only
        self._getters = _collections.deque()
        self._putters = _collections.deque()
        self._unfinished = WaveScalar(0.0)       # SIL-12
        self._finished_waiters = []

    def qsize(self):
        return len(self._queue_ids)              # read from the resident array

    def empty(self):
        return len(self._queue_ids) == 0

    def full(self):
        return self._maxsize > 0 and len(self._queue_ids) >= self._maxsize

    def _wake_getter(self):
        while self._getters:
            fut = self._getters.popleft()
            if not fut.done():
                fut.set_result(True)
                return

    def _wake_putter(self):
        while self._putters:
            fut = self._putters.popleft()
            if not fut.done():
                fut.set_result(True)
                return

    def put_nowait(self, item):
        if self.full():
            raise QueueFull
        self._item_seq += 1
        self._items[self._item_seq] = item       # guest carriage
        # the item's id enters the resident array, in queue order
        self._queue_ids = ResidentArray(
            self._queue_ids.to_list() + [float(self._item_seq)])
        self._unfinished = WaveScalar(self._unfinished.classical + 1)
        self._wake_getter()

    def get_nowait(self):
        ids = self._queue_ids.to_list()          # read back from the resident array
        if not ids:
            raise QueueEmpty
        item_id = int(ids[0])
        self._queue_ids = ResidentArray(ids[1:])
        item = self._items.pop(item_id)
        self._wake_putter()
        return item

    async def put(self, item):
        while self.full():
            loop = _running_loop()
            fut = loop.create_future()
            self._putters.append(fut)
            try:
                await fut
            except CancelledError:
                if fut in self._putters:
                    self._putters.remove(fut)
                raise
        self.put_nowait(item)

    async def get(self):
        while not self._queue_ids:
            loop = _running_loop()
            fut = loop.create_future()
            self._getters.append(fut)
            try:
                await fut
            except CancelledError:
                if fut in self._getters:
                    self._getters.remove(fut)
                raise
        return self.get_nowait()

    def task_done(self):
        if self._unfinished.classical <= 0:
            raise ValueError("task_done() called too many times")
        self._unfinished = WaveScalar(self._unfinished.classical - 1)
        if self._unfinished.classical == 0:
            waiters, self._finished_waiters = self._finished_waiters, []
            for fut in waiters:
                if not fut.done():
                    fut.set_result(True)

    async def join(self):
        if self._unfinished.classical == 0:
            return
        loop = _running_loop()
        fut = loop.create_future()
        self._finished_waiters.append(fut)
        await fut


# ---------------------------------------------------------------- timeouts
class _Timeout:
    """asyncio.timeout / timeout_at — deadline on the field clock (SIL-01).

    On expiry the current task is cancelled and the CancelledError is
    converted to TimeoutError at the context's edge, as documented.
    """

    def __init__(self, deadline, loop=None):
        # absolute loop time as a WaveScalar (SIL-12), or None
        self._deadline = WaveScalar(float(deadline)) if deadline is not None else None
        self._delay = None
        self._loop = loop
        self._handle = None
        self._task = None
        self._expired = False

    @classmethod
    def after(cls, delay, loop=None):
        obj = cls(None, loop=loop)
        obj._delay = float(delay)
        return obj

    async def __aenter__(self):
        loop = self._loop or _running_loop()
        self._loop = loop
        self._task = _current_task()
        if self._deadline is None:
            self._deadline = WaveScalar(loop.time() + self._delay)
        self._handle = loop.call_at(self._deadline.classical, self._on_timeout)
        return self

    def _on_timeout(self):
        self._expired = True
        if self._task is not None:
            self._task.cancel()

    async def __aexit__(self, exc_type, exc, tb):
        if self._handle is not None:
            self._handle.cancel()
        if self._expired and exc_type is CancelledError:
            raise TimeoutError from None
        return False

    def expired(self):
        return self._expired

    def deadline(self):
        return self._deadline.classical if self._deadline is not None else None


def timeout(delay):
    return _Timeout.after(delay)


def timeout_at(when):
    return _Timeout(float(when))


# ------------------------------------------------------------- combinators
def gather(*aws, return_exceptions=False):
    """asyncio.gather at its documented surface, in field form."""
    loop = _running_loop()
    outer = loop.create_future()
    if not aws:
        outer.set_result([])
        return outer
    results = [None] * len(aws)
    state = {"remaining": len(aws), "failed": False}

    def _make_cb(index, child):
        def _cb(fut):
            if state["failed"]:
                return
            if fut.cancelled():
                if return_exceptions:
                    results[index] = CancelledError()
                else:
                    state["failed"] = True
                    outer.cancel()
                    return
            elif fut.exception() is not None:
                if return_exceptions:
                    results[index] = fut.exception()
                else:
                    state["failed"] = True
                    if not outer.done():
                        outer.set_exception(fut.exception())
                    return
            else:
                results[index] = fut.result()
            state["remaining"] -= 1
            if state["remaining"] == 0 and not outer.done():
                outer.set_result(list(results))
        return _cb

    for i, aw in enumerate(aws):
        child = _ensure_future(aw, loop)
        child.add_done_callback(_make_cb(i, child))
    return outer


async def wait(aws, timeout=None, return_when="ALL_COMPLETED"):
    """asyncio.wait at its documented surface, in field form."""
    loop = _running_loop()
    tasks = [_ensure_future(aw, loop) for aw in aws]
    if not tasks:
        return set(), set()
    waiter = loop.create_future()
    remaining = {"n": len(tasks)}

    def _cb(fut):
        remaining["n"] -= 1
        if return_when == "FIRST_COMPLETED" or remaining["n"] == 0:
            if not waiter.done():
                waiter.set_result(True)

    for t in tasks:
        t.add_done_callback(_cb)
    timer = None
    if timeout is not None:
        def _on_timeout():
            if not waiter.done():
                waiter.set_result(True)
        timer = loop.call_later(float(timeout), _on_timeout)
    await waiter
    if timer is not None:
        timer.cancel()
    done = {t for t in tasks if t.done()}
    pending = {t for t in tasks if not t.done()}
    return done, pending


def shield(aw):
    """asyncio.shield at its documented surface, in field form.

    The inner awaitable runs on as its own task; cancelling the outer
    future does not cancel the inner one.
    """
    loop = _running_loop()
    inner = _ensure_future(aw, loop)
    outer = loop.create_future()

    def _cb(fut):
        if outer.done():
            return
        if fut.cancelled():
            outer.cancel()
        elif fut.exception() is not None:
            outer.set_exception(fut.exception())
        else:
            outer.set_result(fut.result())

    inner.add_done_callback(_cb)
    return outer


__all__ = [
    "Loop", "Handle", "TimerHandle", "Future", "Task",
    "Lock", "Event", "Semaphore", "Queue", "QueueEmpty", "QueueFull",
    "new_event_loop", "get_event_loop", "sleep",
    "timeout", "timeout_at", "gather", "wait", "shield",
    "CancelledError", "TimeoutError", "InvalidStateError",
]
