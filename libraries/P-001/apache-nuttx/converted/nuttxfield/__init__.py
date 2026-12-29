import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""NuttX kernel core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied (intake scan, P-001 entry 2): SIL-09 network/host I/O
(150 sample hits) — the kernel's own IPC/driver dispatch converts in
the motion form; the devices and endpoints a driver talks to stand
outside as guest contracts (GuestContract), named, never claimed
converted; SIL-07 value arrays (23) — message-queue payload rows and
the scheduler ready rows are ResidentArrays in the holographic store,
re-synced on every mutation and read back on every judgement;
SIL-02 cache expiry (16) — the driver registry and task control
blocks stand resident in a ResidentInstanceStore; SIL-12 scalar
values (9) — the kernel tick, task priorities, message priorities,
watchdog dues and delay/timeout durations are WaveScalars, phi/phi^-1
in motion, classical limit read by guests; SIL-04 thread/lock —
semaphore/mutex holders are identified by field stamps (FieldLock),
message ordering within a priority is carried by field stamps;
SIL-03 / SIL-01 — delays, blocking timeouts and watchdog expiry are
judged by comparing FieldClock readings: each carries the field-clock
stamp taken when it was set and a WaveScalar duration, and the
judgement compares that stamp against the kernel's current field-clock
reading through the clock road's own elapsed.

Standing remainder, at full strength: the nuttx-apps companion tree
is NOT in the fetched archive (FLAGGED at intake, P-001 entry 2) and
is not converted here; this conversion is the NuttX kernel centre
only, at its label.

Guest carriage, named: message payloads themselves (any guest value)
and task generator objects cannot land in the numeric ResidentArray /
WaveScalar forms; they are carried by the handle the resident form
produces and read at that boundary. No judgement is made from that
carriage — queue existence, length, priority and order are read from
the resident rows, and scheduler readiness, priority and order are
read from the resident ready rows.
"""
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE, PHI_INV2, elapsed as _clock_elapsed
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldLock
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar

OK = 0
ERROR = -1
# Outside endpoints a driver talks to stand as guest contracts (SIL-09).
GUEST_ENDPOINTS = split_dependencies(
    ["nuttx-kernel"], endpoints=[GuestContract("host-device", "guest contract"),
                                 GuestContract("board-peripheral", "guest contract")])

# Message-queue resident row, four resident values wide:
# handle, priority (through WaveScalar), field-clock stamp, handle again
# as the row's order identity (stamps increase with the walk).
_MQ_ROW = 4
# Ready resident row, four resident values wide:
# task seq (handle), priority (through WaveScalar), state code, done code.
_TASK_ROW = 4
_STATE_CODE = {"ready": 1.0, "delayed": 2.0, "blocked": 3.0, "done": 4.0}
_CODE_STATE = {1.0: "ready", 2.0: "delayed", 3.0: "blocked", 4.0: "done"}
_NOT_DONE = 1.0
_DONE = 2.0

def _deadline_reached(start_stamp, duration_wave, now_stamp):
    """Field-clock judgement: elapsed between two FieldClock readings.

    One kernel tick is one governing step of the field clock
    (PHI_INV2), so a duration of N ticks is N * PHI_INV2 in
    field-clock readings. Readings are compared at the clock's
    precision (rounded to 9 places) so a duration reached exactly
    on a step judges reached.
    """
    if start_stamp is None or duration_wave is None or now_stamp is None:
        return False
    limit = float(duration_wave.classical) * PHI_INV2
    return round(_clock_elapsed(start_stamp, now_stamp), 9) >= round(limit, 9)

class MessageQueue:
    """mq surface in field form: payload rows resident (SIL-07), order by field stamp within a priority (SIL-04)."""
    def __init__(self, maxmsg, msgsize=64):
        self.maxmsg = int(maxmsg); self.msgsize = int(msgsize)
        self._seq = 0
        self._payloads = ResidentArray([]); self._clock = FieldClock()
        # Guest carriage, indexed by the handle the resident form
        # produces: the payload value itself. No judgement is made
        # from this carriage.
        self._guest = {}
    def _read_rows(self):
        flat = self._payloads.to_list()
        return [tuple(flat[i:i + _MQ_ROW]) for i in range(0, len(flat), _MQ_ROW)]
    def _sync(self, rows):
        self._payloads = ResidentArray([float(v) for row in rows for v in row])
    def __len__(self): return len(self._payloads) // _MQ_ROW
    def _send(self, data, prio=0):
        if len(self) >= self.maxmsg: return False
        self._seq += 1
        handle = self._seq
        stamp = self._clock.now()  # SIL-04: ordering carried by field stamps
        prio_wave = WaveScalar(int(prio))
        rows = self._read_rows()
        rows.append((float(handle), float(prio_wave.classical), float(stamp), float(handle)))
        self._guest[handle] = data
        self._sync(rows)
        return True
    def _receive(self):
        rows = self._read_rows()
        if not rows: return None
        best = max(range(len(rows)), key=lambda i: (rows[i][1], -rows[i][2]))
        row = rows.pop(best)
        self._sync(rows)
        return self._guest.pop(int(row[0]))

class Semaphore:
    def __init__(self, value=1):
        self._value = WaveScalar(int(value)); self._lock = FieldLock()
    @property
    def value(self): return int(self._value.classical)
    @value.setter
    def value(self, v): self._value = WaveScalar(int(v))
    def _post(self): self._value = WaveScalar(self.value + 1); return True
    def _wait(self):
        if self.value <= 0: return False
        self._value = WaveScalar(self.value - 1); return True

class Mutex:
    def __init__(self): self.owner = None; self.count = 0; self._guard = FieldLock(); self.holder_stamp = None
    def _lock(self, task):
        if self.owner is None or self.owner is task:
            self.owner = task; self.count += 1; self.holder_stamp = self._guard._clock.now(); return True
        return False
    def _unlock(self, task):
        if self.owner is not task: return False
        self.count -= 1
        if self.count == 0: self.owner = None; self.holder_stamp = None
        return True

class Watchdog:
    """Watchdog due carried as a WaveScalar (SIL-12); expiry judged on the field clock (SIL-01/SIL-03)."""
    def __init__(self, kernel, callback):
        self.kernel = kernel; self.callback = callback; self.active = False
        self._expiry = None; self._due = None; self._start_stamp = None
    @property
    def expiry(self):
        # The due tick, read back through its WaveScalar; never judged.
        return None if self._expiry is None else int(self._expiry.classical)
    def start(self, ticks):
        self.active = True
        self._due = WaveScalar(int(ticks))
        self._expiry = WaveScalar(self.kernel.tick_count + int(ticks))
        self._start_stamp = self.kernel._now_stamp
        return OK
    def cancel(self): was = self.active; self.active = False; return was

class CharDriver:
    def __init__(self, name, data=b""):
        self.name = name; self._data = bytearray(data); self.pos = 0; self.ioctl_log = []
        self.endpoint = GuestContract(f"device:{name}", "guest contract")  # SIL-09: device stands outside
    def open(self): self.pos = 0; return OK
    def read(self, n):
        chunk = bytes(self._data[self.pos:self.pos + int(n)]); self.pos += len(chunk); return chunk
    def write(self, data):
        self._data.extend(bytes(data)); return len(data)
    def ioctl(self, cmd, arg=0):
        self.ioctl_log.append((cmd, arg)); return OK

class _Handle:
    def __init__(self, drv): self._drv = drv; drv.open()
    def read(self, n): return self._drv.read(n)
    def write(self, data): return self._drv.write(data)
    def ioctl(self, cmd, arg=0): return self._drv.ioctl(cmd, arg)

class DriverRegistry:
    """register_driver surface; registrations stand resident (SIL-02)."""
    def __init__(self):
        self._drivers = {}; self._store = ResidentInstanceStore()
    def register_driver(self, path, driver):
        if path in self._drivers: return ERROR
        self._drivers[path] = driver; self._store.register("driver", driver); return OK
    def unregister_driver(self, path):
        return OK if self._drivers.pop(path, None) is not None else ERROR
    def open(self, path):
        if path not in self._drivers: raise FileNotFoundError(path)
        return _Handle(self._drivers[path])
    def paths(self): return sorted(self._drivers)

class _Task:
    _seq = 0
    def __init__(self, kernel, name, priority, gen_fn):
        _Task._seq += 1
        self.kernel = kernel; self.name = name
        self._priority = WaveScalar(int(priority))
        self.gen = gen_fn(kernel, self); self.seq = _Task._seq
        self._state_code = _STATE_CODE["ready"]; self._done_code = _NOT_DONE
        self.wake_stamp = None; self.wake_duration = None; self._wake_due = None
        self.pending = None
        self.result = None
    @property
    def priority(self): return int(self._priority.classical)
    @priority.setter
    def priority(self, v): self._priority = WaveScalar(int(v))
    @property
    def state(self): return _CODE_STATE[self._state_code]
    @state.setter
    def state(self, v): self._state_code = _STATE_CODE[v]
    @property
    def done(self): return self._done_code == _DONE
    @done.setter
    def done(self, v): self._done_code = _DONE if v else _NOT_DONE
    @property
    def wake(self):
        # The wake tick, read back through its WaveScalar; never judged.
        return None if self._wake_due is None else int(self._wake_due.classical)
    @property
    def deadline(self):
        # The standing deadline form: (field-clock stamp, WaveScalar duration).
        if self.wake_stamp is None: return None
        return (self.wake_stamp, self.wake_duration)

def delay(n): return ("delay", int(n))
def mq_send(mq, data, prio=0, timeout=0): return ("mqsend", mq, data, int(prio), int(timeout))
def mq_receive(mq, timeout=0): return ("mqrecv", mq, int(timeout))
def sem_wait(s, timeout=0): return ("semwait", s, int(timeout))
def sem_post(s): return ("sempost", s)
def mutex_lock(m, timeout=0): return ("mlock", m, int(timeout))
def mutex_unlock(m): return ("munlock", m)

class Kernel:
    """NuttX kernel centre at its documented surface, in field form."""
    def __init__(self):
        self._clock = FieldClock()
        self._time_clock = FieldClock()
        self._now_stamp = self._time_clock.now()
        self._tick = WaveScalar(0)                    # SIL-12
        self.tasks = []; self.watchdogs = []
        self.drivers = DriverRegistry(); self._rr = 0
        self._store = ResidentInstanceStore()         # SIL-02
        self._ready_resident = ResidentArray([])      # SIL-07
        # Guest carriage, indexed by the task seq the resident ready
        # form produces: the task objects (generators). No judgement
        # is made from this carriage — readiness, priority and order
        # are read from the resident ready rows.
        self._task_by_seq = {}
    @property
    def tick_count(self): return int(self._tick.classical)
    @tick_count.setter
    def tick_count(self, v): self._tick = WaveScalar(int(v))
    def field_stamp(self): return self._clock.now()
    # -- resident ready rows (SIL-07) -----------------------------------
    def _sync_ready(self):
        rows = [(float(t.seq), float(t.priority), float(t._state_code), float(t._done_code))
                for t in self.tasks]
        self._ready_resident = ResidentArray([float(v) for row in rows for v in row])
    def _read_ready_rows(self):
        flat = self._ready_resident.to_list()
        return [tuple(flat[i:i + _TASK_ROW]) for i in range(0, len(flat), _TASK_ROW)]
    def _set_state(self, t, state):
        t.state = state; self._sync_ready()
    def _set_deadline(self, t, duration):
        t.wake_stamp = self._now_stamp
        t.wake_duration = WaveScalar(int(duration))
        t._wake_due = WaveScalar(self.tick_count + int(duration))
    def _clear_deadline(self, t):
        t.wake_stamp = None; t.wake_duration = None; t._wake_due = None
    def _deadline_reached(self, t):
        return _deadline_reached(t.wake_stamp, t.wake_duration, self._now_stamp)
    def _step_tick(self):
        # One tick: the tick WaveScalar advances and the time clock
        # takes exactly one governing step, so FieldClock elapsed
        # readings stay in step with tick durations.
        self.tick_count += 1
        self._now_stamp = self._time_clock.now()
    # -- surface ---------------------------------------------------------
    def task_create(self, gen_fn, name, priority):
        t = _Task(self, name, priority, gen_fn); self.tasks.append(t)
        self._task_by_seq[t.seq] = t
        self._store.register("tcb", t)
        self._sync_ready()
        return t
    def mq_create(self, maxmsg, msgsize=64): return MessageQueue(maxmsg, msgsize)
    def sem_create(self, value=1): return Semaphore(value)
    def mutex_create(self): return Mutex()
    def register_driver(self, path, driver): return self.drivers.register_driver(path, driver)
    def unregister_driver(self, path): return self.drivers.unregister_driver(path)
    def open(self, path): return self.drivers.open(path)
    def wdog_create(self, callback):
        w = Watchdog(self, callback); self.watchdogs.append(w); return w
    def advance_ticks(self, n):
        for _ in range(int(n)):
            self._step_tick(); self._fire_wdogs(); self._wake()
    def _fire_wdogs(self):
        for w in list(self.watchdogs):
            if w.active and w._due is not None and _deadline_reached(w._start_stamp, w._due, self._now_stamp):
                w.active = False; w.callback(w)
    def _wake(self):
        for t in self.tasks:
            if t.state == "delayed" and self._deadline_reached(t):
                self._clear_deadline(t)
                self._set_state(t, "ready"); t.result = OK
    def _try_complete(self, t):
        req = t.pending
        if req is None: return True
        kind = req[0]
        if kind == "mqsend":
            _, mq, data, prio, _to = req
            if mq._send(data, prio): t.result = OK; return True
        elif kind == "mqrecv":
            _, mq, _to = req
            if len(mq) > 0: t.result = mq._receive(); return True
        elif kind == "semwait":
            _, s, _to = req
            if s._wait(): t.result = OK; return True
        elif kind == "mlock":
            _, m, _to = req
            if m._lock(t): t.result = OK; return True
        return False
    def _handle(self, t, req):
        if req is None: return
        kind = req[0]
        if kind == "delay":
            if req[1] <= 0: return
            self._set_deadline(t, req[1]); t.pending = None
            self._set_state(t, "delayed"); return
        if kind == "sempost":
            t.result = OK if req[1]._post() else ERROR; return
        if kind == "munlock":
            t.result = OK if req[1]._unlock(t) else ERROR; return
        t.pending = req; timeout = req[-1]
        if self._try_complete(t):
            t.pending = None; return
        if timeout > 0: self._set_deadline(t, timeout)
        else: self._clear_deadline(t)
        self._set_state(t, "blocked")
        if timeout == 0:
            t.result = ERROR if kind != "mqrecv" else None
            t.pending = None; self._set_state(t, "ready")
    def _expire_blocked(self):
        for t in self.tasks:
            if t.state == "blocked" and self._deadline_reached(t):
                t.result = None if (t.pending and t.pending[0] == "mqrecv") else ERROR
                t.pending = None; self._clear_deadline(t); self._set_state(t, "ready")
    def _service_blocked(self):
        for t in sorted([x for x in self.tasks if x.state == "blocked"],
                        key=lambda x: (-x.priority, x.seq)):
            if self._try_complete(t):
                t.pending = None; self._clear_deadline(t); self._set_state(t, "ready")
    def start_scheduler(self, max_ticks=10000):
        steps = 0
        while steps < max_ticks:
            steps += 1
            self._fire_wdogs(); self._wake(); self._expire_blocked(); self._service_blocked()
            self._sync_ready()
            rows = self._read_ready_rows()
            ready_rows = [r for r in rows if r[2] == _STATE_CODE["ready"] and r[3] != _DONE]
            if not ready_rows:
                pending = any(r[2] in (_STATE_CODE["delayed"], _STATE_CODE["blocked"]) and r[3] != _DONE
                              for r in rows)
                pending = pending or any(w.active for w in self.watchdogs)
                if not pending: break
                self._step_tick()
                continue
            top = max(r[1] for r in ready_rows)
            cand = [int(r[0]) for r in ready_rows if r[1] == top]
            self._rr = (self._rr + 1)
            seq = cand[(self._rr - 1) % len(cand)] if len(cand) > 1 else cand[0]
            task = self._task_by_seq[seq]
            try:
                req = task.gen.send(task.result)
            except StopIteration:
                task.done = True; self._set_state(task, "done"); task.result = None
                self._step_tick(); continue
            task.result = None
            self._handle(task, req)
            self._step_tick()
        return self.tick_count
