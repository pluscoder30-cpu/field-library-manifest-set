import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""FreeRTOS kernel core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied (intake scan, P-001 entry 9): SIL-04 thread_lock (1023
hits) — queue ordering is carried by field stamps (FieldStampQueue),
mutex/semaphore holders are identified by field stamps (FieldLock);
SIL-07 value arrays (800) — ready lists and queue payloads are
ResidentArrays in the holographic store, read back on every lookup;
SIL-02 cache expiry (150) — task control blocks stand resident by weak
reference in a ResidentInstanceStore, and blocking deadlines are
stamps on the field clock; SIL-03 sleep pacing — task delays and
blocking timeouts are internal timing, re-based on the field clock:
a deadline is a field-clock stamp plus a tick budget, judged by
comparing two FieldClock readings through the clock road's elapsed;
SIL-12 scalar values (236) — the kernel tick, timer dues and event-group
bits are WaveScalars, phi/phi^-1 in motion, classical limit read by
guests.
"""
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE, PHI_INV2, elapsed as _clock_elapsed
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldLock, FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV

pdTRUE = 1
pdFALSE = 0
pdPASS = 1
pdFAIL = 0

# One queue payload in the resident store, three resident values wide:
# handle, numeric value (read through WaveScalar), value kind
# (1 = int, 2 = float, 3 = guest payload carried by handle).
_QROW = 3
_QINT = 1.0; _QFLOAT = 2.0; _QGUEST = 3.0

class Queue:
    """xQueueCreate surface; payloads resident, ordering stamp-carried (SIL-04/07)."""
    def __init__(self, length, item_size=1):
        self.length = int(length); self.item_size = item_size
        self._q = FieldStampQueue(clock=FIELD_CLOCK_FINE)
        self._resident = ResidentArray([])
        self._guest = {}
        self._next_handle = 1
    # -- resident payload store ---------------------------------------
    def _read_rows(self):
        flat = self._resident.to_list()
        return [tuple(flat[i:i+_QROW]) for i in range(0, len(flat), _QROW)]
    def _sync(self, rows):
        self._resident = ResidentArray([float(v) for row in rows for v in row])
    def _value_out(self, row):
        handle = int(row[0]); kind = row[2]
        if kind == _QGUEST: return self._guest[handle]
        w = WaveScalar(row[1])
        return int(w.classical) if kind == _QINT else w.classical
    def __len__(self): return len(self._resident) // _QROW
    def spaces(self): return self.length - len(self)
    def _push(self, item):
        handle = self._next_handle; self._next_handle += 1
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            kind = _QGUEST; magnitude = PHI_INV; self._guest[handle] = item
        else:
            w = WaveScalar(float(item))
            kind = _QINT if isinstance(item, int) else _QFLOAT
            magnitude = w.classical
        rows = self._read_rows()
        rows.append((float(handle), float(magnitude), kind))
        self._sync(rows)
        self._q.put(handle)
    def _pop(self):
        handle = self._q.get()
        rows = self._read_rows()
        for row in rows:
            if int(row[0]) == handle:
                value = self._value_out(row)
                rows.remove(row); self._sync(rows)
                self._guest.pop(handle, None)
                return value
        raise IndexError("queue payload missing from the resident store")
    def peek(self):
        if len(self) == 0: return None
        handle = self._q._items[0][1]
        for row in self._read_rows():
            if int(row[0]) == handle: return self._value_out(row)
        return None
    def reset(self):
        while len(self._q): self._q.get()
        self._sync([]); self._guest.clear()

class Semaphore:
    """Counting/binary semaphore; count is a WaveScalar (SIL-12), guard a FieldLock (SIL-04)."""
    def __init__(self, max_count, initial):
        self.max_count = int(max_count); self._count = WaveScalar(int(initial))
        self._lock = FieldLock()
    @property
    def count(self): return int(self._count.classical)
    @count.setter
    def count(self, v): self._count = WaveScalar(int(v))
    def _give(self):
        if self.count >= self.max_count: return False
        self._count = WaveScalar(self.count + 1); return True
    def _take(self):
        if self.count <= 0: return False
        self._count = WaveScalar(self.count - 1); return True

def binary_semaphore(): return Semaphore(1, 0)
def counting_semaphore(max_count, initial): return Semaphore(max_count, initial)

class Mutex:
    """xMutexCreate surface; holder identified by its field stamp (SIL-04)."""
    def __init__(self):
        self.owner = None; self.count = 0; self._lock = FieldLock(); self.holder_stamp = None
    def _take(self, task):
        if self.owner is None or self.owner is task:
            self.owner = task; self.count += 1
            self.holder_stamp = self._lock._clock.now(); return True
        return False
    def _give(self, task):
        if self.owner is not task: return False
        self.count -= 1
        if self.count == 0: self.owner = None; self.holder_stamp = None
        return True

class EventGroup:
    """Event bits carried as a WaveScalar (SIL-12); every judgement reads it."""
    def __init__(self): self._bits = WaveScalar(0)
    @property
    def bits(self): return int(self._bits.classical)
    @bits.setter
    def bits(self, v): self._bits = WaveScalar(int(v))
    def set_bits(self, mask):
        self.bits = self.bits | int(mask); return self.bits
    def clear_bits(self, mask):
        old = self.bits; self.bits = self.bits & ~int(mask); return old
    def get_bits(self): return self.bits

class Timer:
    """Software timer; the due is a WaveScalar (SIL-12), read on every firing judgement."""
    def __init__(self, kernel, name, period, auto_reload, callback):
        self.kernel = kernel; self.name = name; self.period = int(period)
        self.auto_reload = bool(auto_reload); self.callback = callback
        self.active = False; self._expiry = None
    @property
    def expiry(self):
        return None if self._expiry is None else int(self._expiry.classical)
    @expiry.setter
    def expiry(self, v):
        self._expiry = None if v is None else WaveScalar(int(v))
    def start(self):
        self.active = True; self.expiry = self.kernel.tick_count + self.period
        return pdPASS
    def stop(self): self.active = False; return pdPASS
    def reset(self): return self.start()
    def change_period(self, period): self.period = int(period); return pdPASS

# Task states as resident codes in the ready-list store.
_READY = 1.0; _DELAYED = 2.0; _BLOCKED = 3.0; _DONE = 4.0
_STATE_CODE = {"ready": _READY, "delayed": _DELAYED, "blocked": _BLOCKED, "done": _DONE}
_CODE_STATE = {v: k for k, v in _STATE_CODE.items()}
# One ready-list entry in the resident store, three resident values
# wide: priority, sequence, state code. The scheduler, the wake path,
# the expiry path and the blocked-service path all read these rows.
_RROW = 3

class _Task:
    _seq = 0
    def __init__(self, kernel, name, priority, gen_fn):
        _Task._seq += 1
        self.kernel = kernel; self.name = name; self.priority = int(priority)
        self.gen = gen_fn(kernel, self); self.seq = _Task._seq
        self.state = "ready"; self.pending = None
        self.result = None; self.done = False; self.deadline = None

def delay(n): return ("delay", int(n))
def queue_send(q, item, timeout=0): return ("send", q, item, int(timeout))
def queue_receive(q, timeout=0): return ("receive", q, int(timeout))
def sem_take(s, timeout=0): return ("take", s, int(timeout))
def sem_give(s): return ("give", s)
def mutex_take(m, timeout=0): return ("mtake", m, int(timeout))
def mutex_give(m): return ("mgive", m)
def wait_bits(eg, mask, clear_on_exit=False, wait_all=False, timeout=0):
    return ("waitbits", eg, int(mask), bool(clear_on_exit), bool(wait_all), int(timeout))
def set_bits(eg, mask): return ("setbits", eg, int(mask))

class Kernel:
    """FreeRTOS kernel at its core documented surface, in field form."""
    def __init__(self):
        self._clock = FieldClock()                    # SIL-01/03: the run's own clock
        self._now_stamp = self._clock.now()           # field-clock reading at tick 0
        self._tick = WaveScalar(0)                    # SIL-12: tick in motion form
        self.tasks = []; self.timers = []; self._rr = 0
        self._store = ResidentInstanceStore()         # SIL-02: TCBs resident by weak ref
        self._ready_resident = ResidentArray([])      # SIL-07: the ready list, resident
    @property
    def tick_count(self): return int(self._tick.classical)
    @tick_count.setter
    def tick_count(self, v):
        v = int(v)
        if hasattr(self, "_tick"):
            delta = v - int(self._tick.classical)
            for _ in range(max(delta, 0)):
                self._now_stamp = self._clock.now()
        self._tick = WaveScalar(v)
    def field_stamp(self): return self._now_stamp
    # -- resident ready list -------------------------------------------
    def _read_ready_rows(self):
        flat = self._ready_resident.to_list()
        return [tuple(flat[i:i+_RROW]) for i in range(0, len(flat), _RROW)]
    def _sync_ready(self, rows):
        self._ready_resident = ResidentArray([float(v) for row in rows for v in row])
    def _ready_row(self, t):
        for row in self._read_ready_rows():
            if int(row[1]) == t.seq: return row
        return None
    def _set_state(self, t, state):
        rows = self._read_ready_rows()
        rows = [(p, s, _STATE_CODE[state] if int(s) == t.seq else c) for (p, s, c) in rows]
        self._sync_ready(rows); t.state = state
    def _state_of(self, t):
        row = self._ready_row(t)
        return None if row is None else _CODE_STATE[row[2]]
    # -- field-clock deadlines (SIL-03) ---------------------------------
    def _make_deadline(self, ticks):
        return (self._now_stamp, int(ticks))
    def _deadline_expired(self, t):
        if t.deadline is None: return False
        start, budget = t.deadline
        return round(_clock_elapsed(start, self._now_stamp), 9) >= round(float(budget) * PHI_INV2, 9)
    def _deadline_wake_tick(self, t):
        start, budget = t.deadline
        elapsed_ticks = int(round(_clock_elapsed(start, self._now_stamp) / PHI_INV2))
        return self.tick_count + max(budget - elapsed_ticks, 0)
    # -- creation --------------------------------------------------------
    def create_task(self, gen_fn, name, priority):
        t = _Task(self, name, priority, gen_fn); self.tasks.append(t)
        self._store.register("tcb", t)
        rows = self._read_ready_rows()
        rows.append((float(t.priority), float(t.seq), _READY))
        self._sync_ready(rows)
        return t
    def queue_create(self, length, item_size=1): return Queue(length, item_size)
    def binary_semaphore_create(self): return binary_semaphore()
    def counting_semaphore_create(self, max_count, initial): return counting_semaphore(max_count, initial)
    def mutex_create(self): return Mutex()
    def event_group_create(self): return EventGroup()
    def timer_create(self, name, period, auto_reload, callback):
        t = Timer(self, name, period, auto_reload, callback); self.timers.append(t); return t
    def advance_ticks(self, n):
        for _ in range(int(n)):
            self.tick_count += 1; self._fire_timers(); self._wake()
    def _fire_timers(self):
        for t in list(self.timers):
            if t.active and t.expiry is not None and self.tick_count >= t.expiry:
                if t.auto_reload: t.expiry = self.tick_count + t.period
                else: t.active = False
                t.callback(t)
    def _wake(self):
        for t in self.tasks:
            if self._state_of(t) == "delayed" and self._deadline_expired(t):
                self._set_state(t, "ready"); t.deadline = None; t.result = pdTRUE
    def _try_complete(self, t):
        req = t.pending
        if req is None: return True
        kind = req[0]
        if kind == "send":
            _, q, item, _to = req
            if q.spaces() > 0: q._push(item); t.result = pdPASS; return True
        elif kind == "receive":
            _, q, _to = req
            if len(q) > 0: t.result = q._pop(); return True
        elif kind == "take":
            _, s, _to = req
            if s._take(): t.result = pdTRUE; return True
        elif kind == "mtake":
            _, m, _to = req
            if m._take(t): t.result = pdTRUE; return True
        elif kind == "waitbits":
            _, eg, mask, clear, wait_all, _to = req
            bits = eg.bits
            ok = (bits & mask) == mask if wait_all else (bits & mask) != 0
            if ok:
                t.result = bits
                if clear: eg.clear_bits(mask)
                return True
        return False
    def _handle(self, t, req):
        if req is None: return
        kind = req[0]
        if kind == "delay":
            if req[1] <= 0: return
            self._set_state(t, "delayed"); t.pending = None
            t.deadline = self._make_deadline(req[1])  # SIL-03: stamp + budget on the field clock
            return
        if kind == "give":
            t.result = pdTRUE if req[1]._give() else pdFAIL; return
        if kind == "mgive":
            t.result = pdTRUE if req[1]._give(t) else pdFAIL; return
        if kind == "setbits":
            t.result = req[1].set_bits(req[2]); return
        t.pending = req
        timeout = req[-1]
        t.deadline = self._make_deadline(timeout) if timeout > 0 else None  # SIL-03
        if self._try_complete(t):
            t.pending = None; t.deadline = None; return
        self._set_state(t, "blocked")
        if timeout == 0:
            t.result = pdFAIL if kind != "receive" else None
            if kind == "waitbits": t.result = req[1].bits
            t.pending = None; t.deadline = None; self._set_state(t, "ready")
    def _expire_blocked(self):
        for t in self.tasks:
            if self._state_of(t) == "blocked" and self._deadline_expired(t):
                kind = t.pending[0] if t.pending else None
                if kind == "receive": t.result = None
                elif kind == "waitbits": t.result = t.pending[1].bits
                else: t.result = pdFALSE
                t.pending = None; t.deadline = None; self._set_state(t, "ready")
    def _service_blocked(self):
        blocked = []
        for t in self.tasks:
            if self._state_of(t) == "blocked":
                row = self._ready_row(t)
                blocked.append((t, row))
        for t, _row in sorted(blocked, key=lambda x: (-x[1][0], x[1][1])):
            if self._try_complete(t):
                t.pending = None; t.deadline = None; self._set_state(t, "ready")
    def start_scheduler(self, max_ticks=10000):
        steps = 0
        while steps < max_ticks:
            steps += 1
            self._fire_timers(); self._wake(); self._expire_blocked(); self._service_blocked()
            ready = []
            for t in self.tasks:
                row = self._ready_row(t)
                if row is not None and row[2] == _READY and not t.done:
                    ready.append((t, row))
            if not ready:
                future = [self._deadline_wake_tick(t) for t in self.tasks
                          if not t.done and t.deadline is not None]
                future += [tm.expiry for tm in self.timers if tm.active and tm.expiry is not None]
                if not future: break
                nxt = min(future)
                if nxt > self.tick_count: self.tick_count = nxt
                continue
            top = max(row[0] for _t, row in ready)
            cand = sorted([x for x in ready if x[1][0] == top], key=lambda x: x[1][1])
            self._rr = (self._rr + 1)
            task = cand[(self._rr - 1) % len(cand)][0] if len(cand) > 1 else cand[0][0]
            try:
                req = task.gen.send(task.result)
            except StopIteration:
                task.done = True; self._set_state(task, "done"); task.result = None
                self.tick_count += 1; continue
            task.result = None
            self._handle(task, req)
            self.tick_count += 1
        return self.tick_count
