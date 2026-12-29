import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""libuv core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied (intake scan, P-001): SIL-07 value arrays (476 hits) —
the handle queues are ResidentArrays in the holographic store, re-synced
on every mutation and read back for every loop judgement; SIL-09
network/host I/O (643) — the loop's own I/O readiness logic
converts in the motion form, outside endpoints stand as guest
contracts; SIL-12 scalar values (442) — loop times and timer dues are
WaveScalars, phi/phi^-1 in motion, classical limit read by guests;
SIL-04 thread/lock — the threadpool work queue's ordering is
carried by field stamps (FieldStampQueue); SIL-05 RNG/seed — handle
identities drawn from the phi-ratio walk; SIL-06 fs timestamps — fs
event stamps judged on the field clock by comparing field-clock
readings, the path's own record stands as guest data.
"""
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE, PHI, PHI_INV
from sil04_thread_lock import FieldStampQueue
from sil05_rng_seed import PhiWalkRNG
from sil06_fs_timestamps import JudgedTimestamp
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar

UV_RUN_DEFAULT = 0
UV_RUN_ONCE = 1
UV_RUN_NOWAIT = 2
RENAME = 1
CHANGE = 2
# Outside endpoints of the loop's I/O stand as guest contracts (SIL-09).
GUEST_ENDPOINTS = split_dependencies(
    ["libuv-loop"], endpoints=[GuestContract("host-os-poll", "guest contract")])

# Resident handle-queue row (SIL-07): one five-wide row per handle in
# the ResidentArray in the holographic store.
_ROW = 5
_SLOT, _KIND, _ACTIVE, _DUE, _PENDING = range(5)
_KIND_TIMER = 1.0
_KIND_IDLE = 2.0
_KIND_PREPARE = 3.0
_KIND_ASYNC = 4.0
_KIND_FS = 5.0

class Handle:
    def __init__(self, loop):
        self.loop = loop; self.active = False; self._cb = None
        self.identity = loop._rng.random()  # SIL-05: identity off the phi walk
    def start(self, cb):
        self._cb = cb; self.active = True; self.loop._sync_handles(); return 0
    def stop(self):
        self.active = False; self.loop._sync_handles(); return 0
    def is_active(self): return self.active

class Timer(Handle):
    def __init__(self, loop):
        super().__init__(loop); self._due = WaveScalar(0); self.repeat = 0
    @property
    def due(self): return int(self._due.classical)
    def start(self, cb, timeout, repeat=0):
        self._cb = cb; self.active = True
        self._due = WaveScalar(self.loop._now.classical + int(timeout))
        self.repeat = int(repeat); self.loop._sync_handles(); return 0
    def set_repeat(self, repeat): self.repeat = int(repeat)
    def get_repeat(self): return self.repeat
    def again(self):
        if self._cb is not None:
            return self.start(self._cb, self.repeat, self.repeat)
        return 0

class Idle(Handle): pass
class Prepare(Handle): pass

class Async(Handle):
    def __init__(self, loop, cb):
        super().__init__(loop); self._cb = cb; self.active = True; self._pending = False
    def send(self):
        self._pending = True; self.loop._sync_handles(); return 0

class FsEvent(Handle):
    def start(self, path, flags, cb):
        self.path = path; self.flags = flags; self._cb = cb; self.active = True
        # SIL-06: judged-by side taken on the loop's own field clock.
        self.stamp = JudgedTimestamp(clock=self.loop._clock)
        self.loop._sync_handles()
        return 0

class _Work:
    def __init__(self, work_cb, after_cb):
        self.work_cb = work_cb; self.after_cb = after_cb; self.status = None

class Loop:
    """uv_loop_t at its documented surface, in field form."""
    def __init__(self):
        self._clock = FieldClock()                    # SIL-01: the run's own clock
        self._now = WaveScalar(0)                     # SIL-12
        self._stop = False
        self._rng = PhiWalkRNG("libuv-loop")          # SIL-05
        self._handles = ResidentArray([])             # SIL-07: resident handle queues
        self._handle_objs = []  # guest carriage: callbacks, paths, repeat values
        self._work_queue = FieldStampQueue(clock=FIELD_CLOCK_FINE)  # SIL-04
    def now(self): return int(self._now.classical)
    def field_stamp(self): return self._clock.now()
    # -- resident handle queue (SIL-07) --------------------------------
    def _kind_of(self, obj):
        if isinstance(obj, Timer): return _KIND_TIMER
        if isinstance(obj, Idle): return _KIND_IDLE
        if isinstance(obj, Prepare): return _KIND_PREPARE
        if isinstance(obj, Async): return _KIND_ASYNC
        return _KIND_FS
    def _sync_handles(self):
        rows = []
        for slot, obj in enumerate(self._handle_objs):
            rows.extend([
                float(slot), self._kind_of(obj),
                PHI if obj.active else PHI_INV,
                float(obj.due) if isinstance(obj, Timer) else 0.0,
                PHI if (isinstance(obj, Async) and obj._pending) else PHI_INV,
            ])
        self._handles = ResidentArray(rows)
    def _read_rows(self):
        vals = self._handles.to_list()
        return [vals[i:i + _ROW] for i in range(0, len(vals), _ROW)]
    def _register(self, obj):
        self._handle_objs.append(obj); self._sync_handles(); return obj
    def _rows(self, kind, active_only=True):
        self._sync_handles()
        return [r for r in self._read_rows()
                if r[_KIND] == kind and (not active_only or r[_ACTIVE] == PHI)]
    # -- handle factories ----------------------------------------------
    def timer(self):
        return self._register(Timer(self))
    def idle(self):
        return self._register(Idle(self))
    def prepare(self):
        return self._register(Prepare(self))
    def async_handle(self, cb):
        return self._register(Async(self, cb))
    def fs_event(self):
        return self._register(FsEvent(self))
    def queue_work(self, work_cb, after_cb):
        req = _Work(work_cb, after_cb)
        self._work_queue.put(req); return req
    def emit_fs_event(self, path, events, status=0):
        # SIL-06: the event's own stamp is taken on the loop's field
        # clock and judged against each watcher's stamp — the event is
        # dispatched only when its field-clock reading is not older
        # than the reading the watcher took when it started. Both
        # sides of the comparison are FieldClock readings.
        event_stamp = JudgedTimestamp(clock=self._clock)
        for r in self._rows(_KIND_FS):
            f = self._handle_objs[int(r[_SLOT])]
            if f.path == path and f._cb:  # path is guest data, matched as carried
                if event_stamp.is_older_than(f.stamp):
                    continue
                f.last_event_stamp = event_stamp.field_stamp
                f._cb(f, path, events, status)
    def stop(self): self._stop = True
    def _alive(self):
        self._sync_handles()
        rows = self._read_rows()
        alive = any(r[_ACTIVE] == PHI and r[_KIND] in (_KIND_TIMER, _KIND_IDLE, _KIND_PREPARE)
                    for r in rows)
        pending = any(r[_PENDING] == PHI for r in rows)
        return alive or pending or len(self._work_queue) > 0
    def _step(self):
        timer_rows = self._rows(_KIND_TIMER)
        if timer_rows:
            dues = [r[_DUE] for r in timer_rows]
            nxt = min(dues)
            if nxt > self.now():
                self._now = WaveScalar(nxt)
            due_rows = sorted([r for r in timer_rows if r[_DUE] <= self.now()],
                              key=lambda r: r[_DUE])
            for r in due_rows:
                t = self._handle_objs[int(r[_SLOT])]
                if t.repeat:
                    t._due = WaveScalar(self.now() + t.repeat)
                else:
                    t.active = False
                self._sync_handles()
                t._cb(t)
        for r in self._rows(_KIND_IDLE):
            h = self._handle_objs[int(r[_SLOT])]
            if h._cb: h._cb(h)
        for r in self._rows(_KIND_PREPARE):
            h = self._handle_objs[int(r[_SLOT])]
            if h._cb: h._cb(h)
        for r in self._rows(_KIND_ASYNC, active_only=False):
            if r[_PENDING] != PHI: continue
            a = self._handle_objs[int(r[_SLOT])]
            a._pending = False; self._sync_handles()
            if a._cb: a._cb(a)
        while len(self._work_queue):
            req = self._work_queue.get()
            req.status = req.work_cb()
            if req.after_cb: req.after_cb(req, req.status)
    def run(self, mode=UV_RUN_DEFAULT):
        self._stop = False
        if mode == UV_RUN_NOWAIT:
            self._step(); return 1 if self._alive() else 0
        while not self._stop and self._alive():
            self._step()
            if mode == UV_RUN_ONCE: break
        return 1 if self._alive() else 0

def default_loop():
    return Loop()
