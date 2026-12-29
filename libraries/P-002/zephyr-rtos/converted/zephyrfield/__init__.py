import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""Zephyr RTOS kernel core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied (intake scan, P-002 entry 14): SIL-02 cache expiry
(333 hits) — thread control blocks and kernel objects stand resident
by weak reference in a ResidentInstanceStore, and object lifetime is
the store's; SIL-04 thread lock (66) — message-queue and work-queue
ordering is carried by field stamps (FieldStampQueue), mutex holders
are identified by field stamps (FieldLock), and mutex re-entry and
unlock are judged by comparing the presenting thread's carried stamp
against the FieldLock holder stamp read back; SIL-07 value arrays (76)
— ready lists, queue payloads, pipe bytes, slab and heap arenas are
ResidentArrays in the holographic store, read back on every use;
SIL-01 host clock / SIL-03 sleep pacing — the kernel clock is the
field clock (FieldClock): every tick advance takes a field-clock
reading, and sleeps, blocking timeouts and timer firings are judged
by comparing two FieldClock readings through the clock road's own
elapsed, never on a plain tick sum; SIL-12 scalar values (108) —
the kernel tick, semaphore counts, mutex recursion counts, timer
dues and thread wake ticks are WaveScalars, phi/phi^-1 in motion,
classical limit read by guests.
"""
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE, PHI_INV2, elapsed as _clock_elapsed
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldLock, FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

K_NO_WAIT = 0
K_FOREVER = -1
EAGAIN = 11
ENOMEM = 12
EBUSY = 16
EINVAL = 22
ENOMSG = 42

def K_MSEC(ms): return int(ms)
def K_TICKS(t): return int(t)

def _ticks_in_clock_units(ticks):
    # One kernel tick is one governing step of the field clock
    # (PHI_INV2), so N ticks span N * PHI_INV2 in field-clock readings.
    return float(ticks) * PHI_INV2

def _deadline_reached(start_stamp, ticks, now_stamp):
    # The judgement compares two FieldClock readings through the clock
    # road's own elapsed, at the clock's precision (rounded to 9 places).
    if start_stamp is None or now_stamp is None:
        return False
    return round(_clock_elapsed(start_stamp, now_stamp), 9) >= round(_ticks_in_clock_units(ticks), 9)

class Semaphore:
    """k_sem surface; count is a WaveScalar (SIL-12), guard a FieldLock (SIL-04)."""
    def __init__(self, initial=0, limit=1):
        self.limit = int(limit); self._count = WaveScalar(int(initial))
        self._lock = FieldLock()
    @property
    def count(self): return int(self._count.classical)
    @count.setter
    def count(self, v): self._count = WaveScalar(int(v))
    def count_get(self): return self.count
    def _give(self):
        if self.count >= self.limit: return
        self._count = WaveScalar(self.count + 1); return True
    def _take(self):
        if self.count <= 0: return False
        self._count = WaveScalar(self.count - 1); return True
    def reset(self): self._count = WaveScalar(0)

def sem_init(initial=0, limit=1): return Semaphore(initial, limit)

class Mutex:
    """k_mutex surface; holder identified by its field stamp (SIL-04).

    The grant takes a holder stamp through the FieldLock: _lock calls
    FieldLock.acquire, and the stamp it returns is the holder's
    credential, carried on the holder thread itself. Every later
    judgement — recursive re-entry and unlock — reads the holder stamp
    back from the FieldLock (holder_stamp()) and compares the stamp
    the presenting thread carries against that read-back; no judgement
    is made from owner identity. The recursion count is a WaveScalar
    (SIL-12), read back through its classical limit. _holder is guest
    carriage only: the surface's name for the holder, never judged from.
    """
    def __init__(self):
        self._guard = FieldLock(); self._count = WaveScalar(0); self._holder = None
    @property
    def count(self): return int(self._count.classical)
    @count.setter
    def count(self, v): self._count = WaveScalar(int(v))
    @property
    def owner(self): return self._holder
    @owner.setter
    def owner(self, thread): self._holder = thread
    @property
    def holder_stamp(self): return self._guard.holder_stamp()
    def _thread_stamp(self, thread):
        stamps = getattr(thread, "_mutex_stamps", None)
        return None if stamps is None else stamps.get(id(self))
    def _lock(self, thread):
        holder = self._guard.holder_stamp()
        if holder is None:
            stamp = self._guard.acquire()
            if self._guard.holder_stamp() != stamp: return False
            if getattr(thread, "_mutex_stamps", None) is None: thread._mutex_stamps = {}
            thread._mutex_stamps[id(self)] = stamp
            self._holder = thread; self._count = WaveScalar(1); return True
        carried = self._thread_stamp(thread)
        if carried is not None and carried == holder:
            self._count = WaveScalar(int(self._count.classical) + 1); return True
        return False
    def _unlock(self, thread):
        holder = self._guard.holder_stamp()
        if holder is None: return False
        carried = self._thread_stamp(thread)
        if carried is None or carried != holder: return False
        self._count = WaveScalar(int(self._count.classical) - 1)
        if int(self._count.classical) == 0:
            self._guard.release(); del thread._mutex_stamps[id(self)]; self._holder = None
        return True

# MsgQ resident row, three resident values wide:
# handle, numeric magnitude (read through WaveScalar), value kind
# (1 = int, 2 = float, 3 = guest payload carried by handle).
_MQ_ROW = 3
_MQ_INT = 1.0; _MQ_FLOAT = 2.0; _MQ_GUEST = 3.0

class MsgQ:
    """k_msgq surface; ordering by field stamps (SIL-04), payloads resident (SIL-07)."""
    def __init__(self, msg_size, max_msgs):
        self.msg_size = int(msg_size); self.max_msgs = int(max_msgs)
        self._q = FieldStampQueue(clock=FIELD_CLOCK_FINE)
        self._resident = ResidentArray([])
        self._next_handle = 1
        # Guest carriage, indexed by the handle the resident form
        # produces: non-numeric messages cannot land in the numeric
        # resident form; they are carried by handle and read at that
        # boundary. No judgement is made from this carriage — counts
        # and payload read-back are read from the resident store.
        self._guest = {}
    def _read_rows(self):
        flat = self._resident.to_list()
        return [tuple(flat[i:i+_MQ_ROW]) for i in range(0, len(flat), _MQ_ROW)]
    def _sync(self, rows):
        self._resident = ResidentArray([float(v) for row in rows for v in row])
    def num_used(self): return len(self._resident) // _MQ_ROW
    def num_free(self): return self.max_msgs - self.num_used()
    def _put(self, msg):
        handle = self._next_handle; self._next_handle += 1
        if isinstance(msg, bool) or not isinstance(msg, (int, float)):
            kind = _MQ_GUEST; magnitude = 0.6180339887498949; self._guest[handle] = msg
        else:
            w = WaveScalar(float(msg))
            kind = _MQ_INT if isinstance(msg, int) else _MQ_FLOAT
            magnitude = w.classical
        rows = self._read_rows()
        rows.append((float(handle), float(magnitude), kind))
        self._sync(rows)
        self._q.put(handle)
    def _get(self):
        handle = self._q.get()
        rows = self._read_rows()
        for row in rows:
            if row[0] == float(handle):
                rows.remove(row); self._sync(rows)
                if row[2] == _MQ_GUEST: return self._guest.pop(handle)
                w = WaveScalar(row[1])
                return int(w.classical) if row[2] == _MQ_INT else w.classical
        raise IndexError("msgq resident row missing for stamped handle")
    def purge(self):
        while len(self._q): self._q.get()
        self._sync([]); self._guest.clear()

class Pipe:
    """k_pipe surface; the byte stream stands resident (SIL-07), read back on every use."""
    def __init__(self, size):
        self.size = int(size)
        self._resident = ResidentArray([])
    def _read_bytes(self):
        return [int(WaveScalar(v).classical) for v in self._resident.to_list()]
    def _sync(self, vals):
        self._resident = ResidentArray([float(WaveScalar(float(v)).classical) for v in vals])
    def buffered(self): return len(self._resident)
    def _put(self, data, min_xfer):
        cur = self._read_bytes()
        space = self.size - len(cur)
        n = min(space, len(data))
        cur.extend(int(b) for b in data[:n]); self._sync(cur); return n
    def _get(self, want, min_xfer):
        cur = self._read_bytes()
        if len(cur) < min_xfer: return b""
        n = min(want, len(cur))
        out = bytes(cur[:n]); self._sync(cur[n:]); return out

class Timer:
    """k_timer surface; the due is a WaveScalar (SIL-12), firing judged on the field clock."""
    def __init__(self, kernel, expiry_fn=None, stop_fn=None):
        self.kernel = kernel; self.expiry_fn = expiry_fn; self.stop_fn = stop_fn
        self.active = False; self.period = 0
        self._status = WaveScalar(0); self._due = WaveScalar(0); self._has_due = False
        self._stamp = None; self._duration_ticks = 0
    @property
    def expiry(self):
        return int(self._due.classical) if self._has_due else None
    @expiry.setter
    def expiry(self, v):
        if v is None: self._has_due = False
        else: self._due = WaveScalar(int(v)); self._has_due = True
    def start(self, duration, period):
        self.period = int(period)
        self.active = True
        self._due = WaveScalar(self.kernel.uptime + int(duration)); self._has_due = True
        self._stamp = self.kernel._now_stamp; self._duration_ticks = int(duration)
    def stop(self):
        was = self.active; self.active = False
        if was and self.stop_fn: self.stop_fn(self)
    def status_get(self):
        s = int(self._status.classical); self._status = WaveScalar(0); return s
    def status_sync(self): return self.status_get()
    def remaining_get(self):
        if not self.active or not self._has_due: return 0
        return max(0, int(self._due.classical) - self.kernel.uptime)

class Work:
    def __init__(self, handler): self.handler = handler; self.queue = None

class WorkQueue:
    """k_work_queue surface; submission order carried by field stamps (SIL-04)."""
    def __init__(self, kernel, name, priority=10):
        self.kernel = kernel; self.name = name; self.priority = int(priority)
        self._pending = []; self._stamps = FieldStampQueue(clock=FIELD_CLOCK_FINE)
    def submit(self, work):
        if work in self._pending: return 1
        work.queue = self; self._pending.append(work); self._stamps.put(work); return 1
    def _drain(self):
        while len(self._stamps):
            w = self._stamps.get()
            if w in self._pending: self._pending.remove(w)
            w.handler(w)

class MemSlab:
    """k_mem_slab surface; free list a field-stamp queue (SIL-04), arena resident (SIL-07)."""
    def __init__(self, block_size, num_blocks):
        self.block_size = int(block_size); self.num_blocks = int(num_blocks)
        self._freeq = FieldStampQueue(clock=FIELD_CLOCK_FINE)
        for i in range(int(num_blocks)): self._freeq.put(i)
        self._used = {}; self._used_count = WaveScalar(0)
        self._arena = ResidentArray([0.0] * (int(block_size) * int(num_blocks)))
    def _arena_read(self):
        return self._arena.to_list()
    def num_used(self): return int(self._used_count.classical)
    def num_free(self): return len(self._freeq)
    def _alloc(self):
        if not len(self._freeq): return None
        i = self._freeq.get()
        arena = self._arena_read()
        blk = bytearray(int(WaveScalar(v).classical) for v in arena[i*self.block_size:(i+1)*self.block_size])
        self._used[i] = blk
        self._used_count = WaveScalar(self.num_used() + 1); return blk
    def free(self, blk):
        for i, b in list(self._used.items()):
            if b is blk:
                arena = self._arena_read()
                for j, byte in enumerate(bytes(blk)):
                    arena[i*self.block_size + j] = float(WaveScalar(float(byte)).classical)
                self._arena = ResidentArray(arena)
                del self._used[i]; self._freeq.put(i)
                self._used_count = WaveScalar(self.num_used() - 1); return

class Heap:
    """k_heap surface; arena and free list both resident (SIL-07), read back on every use."""
    def __init__(self, size):
        self.size = int(size); self._allocs = {}
        self._arena = ResidentArray([0.0] * int(size))
        self._resident_free = ResidentArray([0.0, float(size)])
    def _read_free(self):
        flat = self._resident_free.to_list()
        return [(int(flat[i]), int(flat[i+1])) for i in range(0, len(flat), 2)]
    def _sync_free(self, free_list):
        self._resident_free = ResidentArray([float(v) for off, sz in free_list for v in (off, sz)])
    def _alloc(self, nbytes):
        n = int(nbytes)
        free_list = self._read_free()
        for idx, (off, sz) in enumerate(free_list):
            if sz >= n:
                arena = self._arena.to_list()
                blk = bytearray(int(WaveScalar(v).classical) for v in arena[off:off+n])
                self._allocs[id(blk)] = (off, n, blk)
                if sz == n: free_list.pop(idx)
                else: free_list[idx] = (off + n, sz - n)
                self._sync_free(free_list); return blk
        return None
    def free(self, blk):
        rec = self._allocs.pop(id(blk), None)
        if rec:
            arena = self._arena.to_list()
            for j, byte in enumerate(bytes(blk)):
                arena[rec[0] + j] = float(WaveScalar(float(byte)).classical)
            self._arena = ResidentArray(arena)
            free_list = self._read_free()
            free_list.append((rec[0], rec[1])); free_list.sort()
            merged = []
            for off, sz in free_list:
                if merged and merged[-1][0] + merged[-1][1] == off:
                    merged[-1] = (merged[-1][0], merged[-1][1] + sz)
                else: merged.append((off, sz))
            self._sync_free(merged)
    def alloc(self, nbytes): return self._alloc(nbytes)

class _Thread:
    _seq = 0
    def __init__(self, kernel, name, priority, gen_fn):
        _Thread._seq += 1
        self.kernel = kernel; self.name = name; self.priority = int(priority)
        self.gen = gen_fn(kernel, self); self.seq = _Thread._seq
        self.state = "ready"; self.pending = None
        self.result = None; self.done = False; self.slice_used = 0
        self._wake_wave = None
        self.deadline_stamp = None; self.deadline_ticks = None
    @property
    def wake(self):
        return int(self._wake_wave.classical) if self._wake_wave is not None else None
    @wake.setter
    def wake(self, v):
        self._wake_wave = WaveScalar(int(v)) if v is not None else None

def sleep(ticks): return ("sleep", int(ticks))
def sem_take(s, timeout=K_FOREVER): return ("semtake", s, int(timeout))
def sem_give(s): return ("semgive", s)
def mutex_lock(m, timeout=K_FOREVER): return ("mlock", m, int(timeout))
def mutex_unlock(m): return ("munlock", m)
def msgq_put(q, msg, timeout=K_FOREVER): return ("put", q, msg, int(timeout))
def msgq_get(q, timeout=K_FOREVER): return ("get", q, int(timeout))
def pipe_put(p, data, min_xfer=1, timeout=K_FOREVER):
    return ("pput", p, bytes(data), int(min_xfer), int(timeout))
def pipe_get(p, want, min_xfer=1, timeout=K_FOREVER):
    return ("pget", p, int(want), int(min_xfer), int(timeout))
def slab_alloc(s, timeout=K_NO_WAIT): return ("salloc", s, int(timeout))

# Ready resident row, two resident values wide: thread seq, priority
# (read through WaveScalar). The ready list itself is these rows.
_RD_ROW = 2

class Kernel:
    """Zephyr kernel at its core documented surface, in field form."""
    def __init__(self):
        self._tick = WaveScalar(0)                    # SIL-12: kernel tick in motion form
        self._clock = FieldClock()                    # SIL-01: the run's own clock
        self._now_stamp = self._clock.stamp()         # field-clock reading at tick 0
        self.threads = []; self.timers = []
        self.work_queues = []
        self._slice_ticks = 0; self._slice_prio = 0; self._current = None
        self._store = ResidentInstanceStore()         # SIL-02: TCBs resident by weak ref
        self._ready_resident = ResidentArray([])      # SIL-07: the ready list
    @property
    def uptime(self): return int(self._tick.classical)
    @uptime.setter
    def uptime(self, v):
        old = int(self._tick.classical); new = int(v)
        if new > old:
            for _ in range(new - old):
                self._now_stamp = self._clock.stamp()
        self._tick = WaveScalar(new)
    def field_stamp(self): return self._now_stamp
    def _sync_ready(self):
        rows = []
        for x in self.threads:
            if not x.done and x.state == "ready":
                rows.append((float(x.seq), float(WaveScalar(float(x.priority)).classical)))
        self._ready_resident = ResidentArray([v for row in rows for v in row])
    def _ready_threads(self):
        flat = self._ready_resident.to_list()
        by_seq = {x.seq: x for x in self.threads}
        out = []
        for i in range(0, len(flat), _RD_ROW):
            t = by_seq.get(int(flat[i]))
            if t is not None: out.append(t)
        return out
    def _ready_priority(self, t):
        flat = self._ready_resident.to_list()
        for i in range(0, len(flat), _RD_ROW):
            if int(flat[i]) == t.seq: return int(WaveScalar(flat[i+1]).classical)
        return int(t.priority)
    def thread_create(self, gen_fn, name, priority):
        t = _Thread(self, name, priority, gen_fn); self.threads.append(t)
        self._store.register("tcb", t)
        self._sync_ready()
        return t
    def sem_init(self, initial=0, limit=1): return Semaphore(initial, limit)
    def mutex_init(self): return Mutex()
    def msgq_init(self, msg_size, max_msgs): return MsgQ(msg_size, max_msgs)
    def pipe_init(self, size): return Pipe(size)
    def timer_init(self, expiry_fn=None, stop_fn=None):
        t = Timer(self, expiry_fn, stop_fn); self.timers.append(t); return t
    def work_queue_start(self, name, priority=10):
        wq = WorkQueue(self, name, priority); self.work_queues.append(wq); return wq
    def work_init(self, handler): return Work(handler)
    def mem_slab_init(self, block_size, num_blocks): return MemSlab(block_size, num_blocks)
    def heap_init(self, size): return Heap(size)
    def uptime_get(self): return self.uptime
    def sched_time_slice_set(self, slice_ticks, prio):
        self._slice_ticks = int(slice_ticks); self._slice_prio = int(prio)
    def advance_ticks(self, n):
        for _ in range(int(n)):
            self.uptime += 1; self._fire_timers(); self._wake()
    def _fire_timers(self):
        for t in list(self.timers):
            if t.active and t._stamp is not None and _deadline_reached(t._stamp, t._duration_ticks, self._now_stamp):
                t._status = WaveScalar(int(t._status.classical) + 1)
                if t.period > 0:
                    t._due = WaveScalar(self.uptime + t.period); t._has_due = True
                    t._stamp = self._now_stamp; t._duration_ticks = t.period
                else: t.active = False
                if t.expiry_fn: t.expiry_fn(t)
    def _wake(self):
        for t in self.threads:
            if t.state == "delayed" and t.deadline_stamp is not None and _deadline_reached(t.deadline_stamp, t.deadline_ticks, self._now_stamp):
                t.state = "ready"; t.result = 0; t.deadline_stamp = None; t.deadline_ticks = None; t.wake = None
    def _try_complete(self, t):
        req = t.pending
        if req is None: return True
        kind = req[0]
        if kind == "semtake":
            _, s, _to = req
            if s._take(): t.result = 0; return True
        elif kind == "mlock":
            _, m, _to = req
            if m._lock(t): t.result = 0; return True
        elif kind == "put":
            _, q, msg, _to = req
            if q.num_free() > 0: q._put(msg); t.result = 0; return True
        elif kind == "get":
            _, q, _to = req
            if q.num_used() > 0: t.result = q._get(); return True
        elif kind == "pput":
            _, p, data, min_xfer, _to = req
            n = p._put(data, min_xfer)
            if n >= min_xfer or n == len(data): t.result = n; return True
        elif kind == "pget":
            _, p, want, min_xfer, _to = req
            out = p._get(want, min_xfer)
            if out: t.result = out; return True
        elif kind == "salloc":
            _, s, _to = req
            blk = s._alloc()
            if blk is not None: t.result = blk; return True
        return False
    def _fail_result(self, req):
        kind = req[0]
        if kind == "get": return -ENOMSG
        if kind == "salloc": return -ENOMEM
        if kind in ("pput", "pget"): return -EAGAIN
        return -EAGAIN
    def _handle(self, t, req):
        if req is None: return
        kind = req[0]
        if kind == "sleep":
            if req[1] <= 0: return
            t.state = "delayed"; t.wake = self.uptime + req[1]; t.pending = None
            t.deadline_stamp = self._now_stamp; t.deadline_ticks = int(req[1])
            return
        if kind == "semgive":
            req[1]._give(); t.result = 0; return
        if kind == "munlock":
            t.result = 0 if req[1]._unlock(t) else -EINVAL; return
        t.pending = req
        timeout = req[-1]
        if timeout > 0:
            t.deadline_stamp = self._now_stamp; t.deadline_ticks = int(timeout)
        if self._try_complete(t):
            t.pending = None; t.deadline_stamp = None; t.deadline_ticks = None; return
        if timeout == K_NO_WAIT:
            if kind == "put": t.result = -ENOMSG
            else: t.result = self._fail_result(req)
            t.pending = None; t.state = "ready"; t.deadline_stamp = None; t.deadline_ticks = None; return
        t.state = "blocked"
        t.wake = (self.uptime + timeout) if timeout > 0 else None
    def _expire_blocked(self):
        for t in self.threads:
            if t.state == "blocked" and t.deadline_stamp is not None and _deadline_reached(t.deadline_stamp, t.deadline_ticks, self._now_stamp):
                t.result = self._fail_result(t.pending)
                t.pending = None; t.state = "ready"; t.deadline_stamp = None; t.deadline_ticks = None; t.wake = None
    def _service_blocked(self):
        for t in sorted([x for x in self.threads if x.state == "blocked"],
                        key=lambda x: (x.priority, x.seq)):
            if self._try_complete(t):
                t.pending = None; t.state = "ready"; t.wake = None; t.deadline_stamp = None; t.deadline_ticks = None
    def _drain_work(self):
        for wq in self.work_queues: wq._drain()
    def _pick(self, ready):
        top = min(self._ready_priority(t) for t in ready)
        cand = sorted([t for t in ready if self._ready_priority(t) == top], key=lambda x: x.seq)
        cur = self._current
        if cur in cand:
            if self._slice_ticks > 0 and top <= self._slice_prio \
                    and cur.slice_used >= self._slice_ticks:
                nxt = cand[(cand.index(cur) + 1) % len(cand)]
                cur.slice_used = 0; return nxt
            return cur
        return cand[0]
    def start_scheduler(self, max_ticks=100000):
        steps = 0
        while steps < max_ticks:
            steps += 1
            self._fire_timers(); self._wake(); self._expire_blocked(); self._service_blocked()
            self._sync_ready()
            ready = self._ready_threads()
            if not ready:
                self._drain_work()
                future = [t.wake for t in self.threads if not t.done and t.wake is not None]
                future += [tm.expiry for tm in self.timers if tm.active and tm.expiry is not None]
                if not future: break
                nxt = min(future)
                if nxt > self.uptime: self.uptime = nxt
                continue
            task = self._pick(ready)
            if task is not self._current:
                if self._current is not None: self._current.slice_used = 0
                self._current = task
            task.slice_used += 1
            try:
                req = task.gen.send(task.result)
            except StopIteration:
                task.done = True; task.state = "done"; task.result = None
                if self._current is task: self._current = None
                self.uptime += 1; continue
            task.result = None
            self._handle(task, req)
            if task.state != "ready" and self._current is task: self._current = None
            self.uptime += 1
        self._drain_work()
        return self.uptime
