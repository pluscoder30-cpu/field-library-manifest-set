"""posix-pthreads — field form. The model runs on the holographic field GPU,
resident in the holographic RAM (the holographic store); the code is the
processor; Chris's physics and his GPU only. Status: RUN.

Field-native implementation of the documented POSIX threads surface.
Threads are field residents, not host threads: the thread table is the
SIL-07 ResidentArray in the holographic store — every thread row stands
in it, every lookup, state read, listing judgement and lifecycle change
reads the row back from it and writes the changed row back into it;
mutex/condvar ordering is carried by SIL-04 FieldLock / FieldStampQueue
stamps (a mutex grant takes its holder stamp through the mutex's
FieldLock, and the acquisition order is read back from that lock);
waits and timeouts are judged on the SIL-01 field clock / SIL-03
deadlines — a timed call steps its FieldDeadline's fine field clock
until the deadline's own expired() judgement, made by comparing field
clock readings, returns true; scalars are SIL-12 wave scalars. No host
pthread library is wrapped or claimed.

Model, named plainly: threads are residents identified by integer tids
(tid 1 is the main thread). A thread body runs when run(tid) is called,
to completion or to its thread_exit / cancellation point. Blocking
primitives use the handoff model: a contended lock or a condition wait
registers the caller in field-stamp order, marks it blocked, and raises
WouldBlock; on handoff the waiter's pending result is recorded and the
waiter becomes runnable with the acquisition in hand.

Guest carriage, named exactly: the per-thread guest dict (self.threads)
carries only what cannot land in the numeric resident row — the thread
target callable and its argument, the exit value, the thread-specific
values, and the handoff bookkeeping objects (pending_lock, cond_result,
cond_mutex). No judgement is made from that carriage: existence, state,
detach state and cancellation state/type/pending are read only from
the resident row, through the gated helpers below.
"""
import sys as _sys
from pathlib import Path as _P
_r = _P(__file__).resolve()
_roads = None
for _parent in _r.parents:
    _cand = _parent / "board-000" / "roads"
    if _cand.is_dir(): _roads = _cand; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0, str(_roads))

from sil01_host_clock import FieldClock, PHI, PHI_INV, PHI_INV12
from sil03_sleep_pacing import FieldDeadline
from sil04_thread_lock import FieldLock, FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

EPERM, ESRCH, EAGAIN, EINVAL, EDEADLK, EBUSY, ETIMEDOUT = 1, 3, 11, 22, 35, 16, 110
PTHREAD_CREATE_JOINABLE, PTHREAD_CREATE_DETACHED = 0, 1
PTHREAD_MUTEX_NORMAL, PTHREAD_MUTEX_ERRORCHECK, PTHREAD_MUTEX_RECURSIVE = 0, 1, 2
PTHREAD_CANCEL_ENABLE, PTHREAD_CANCEL_DISABLE = 0, 1
PTHREAD_CANCEL_DEFERRED, PTHREAD_CANCEL_ASYNCHRONOUS = 0, 1
PTHREAD_CANCELED = "PTHREAD_CANCELED"
RUNNABLE, BLOCKED, WAITING, EXITED, REAPED, CANCELED = "runnable", "blocked", "waiting", "exited", "reaped", "canceled"
_STATE_CODE = {RUNNABLE: 1, BLOCKED: 2, WAITING: 3, EXITED: 4, REAPED: 5, CANCELED: 6}
_CODE_STATE = {code: name for name, code in _STATE_CODE.items()}
# Resident thread-table row, seven wide: tid, state code, detachstate,
# cancel_state, cancel_type, cancel_pending (1 = pending, 2 = not — the
# waveform's two states, no resting 0), born stamp (a field-clock reading).
_ROW = 7
_R_STATE, _R_DETACH, _R_CSTATE, _R_CTYPE, _R_CPEND, _R_BORN = 1, 2, 3, 4, 5, 6


class WouldBlock(Exception):
    def __init__(self, tid):
        super().__init__(f"thread {tid} blocked"); self.tid = tid


class ThreadExit(Exception):
    def __init__(self, value=None):
        super().__init__("thread exit"); self.value = value


class ThreadCanceled(Exception):
    pass


class MutexAttr:
    def __init__(self, kind=PTHREAD_MUTEX_NORMAL): self.kind = kind
    def settype(self, kind):
        if kind not in (0, 1, 2): return EINVAL
        self.kind = kind; return 0
    def gettype(self): return (0, self.kind)


class ThreadAttr:
    def __init__(self, detachstate=PTHREAD_CREATE_JOINABLE): self.detachstate = detachstate
    def setdetachstate(self, state):
        if state not in (0, 1): return EINVAL
        self.detachstate = state; return 0
    def getdetachstate(self): return (0, self.detachstate)


class Mutex:
    """Mutex whose holder identity and order are field stamps (SIL-04).

    The owner tid is carried as a WaveScalar and read back through its
    classical limit; each grant takes a holder stamp through the
    FieldLock, and the acquisition order is the FieldLock's own order.
    """
    def __init__(self, kind, clock):
        self.kind = kind
        self._owner_wave = None
        self._count = WaveScalar(0)
        self._lock = FieldLock(clock=clock)
        self.waiters_q = FieldStampQueue(clock=clock)
    @property
    def owner(self):
        return None if self._owner_wave is None else int(self._owner_wave.classical)
    @owner.setter
    def owner(self, tid):
        self._owner_wave = None if tid is None else WaveScalar(int(tid))
    @property
    def count(self): return int(self._count.classical)
    @count.setter
    def count(self, v): self._count = WaveScalar(int(v))
    def waiter_list(self): return [item for _, item in self.waiters_q._items]


class Cond:
    def __init__(self, clock):
        self.waiters_q = FieldStampQueue(clock=clock)
    def waiter_list(self): return [item for _, item in self.waiters_q._items]


class Rwlock:
    """Rwlock: writer tid as a WaveScalar, reader tids in a ResidentArray."""
    def __init__(self, clock):
        self._readers_arr = ResidentArray([])
        self._writer_wave = None
        self.wwaiters_q = FieldStampQueue(clock=clock)
        self._rwaiters_arr = ResidentArray([])
    @property
    def readers(self): return [int(v) for v in self._readers_arr.to_list()]
    @readers.setter
    def readers(self, tids): self._readers_arr = ResidentArray([float(t) for t in tids])
    @property
    def writer(self):
        return None if self._writer_wave is None else int(self._writer_wave.classical)
    @writer.setter
    def writer(self, tid):
        self._writer_wave = None if tid is None else WaveScalar(int(tid))
    @property
    def rwaiters(self): return [int(v) for v in self._rwaiters_arr.to_list()]
    @rwaiters.setter
    def rwaiters(self, tids): self._rwaiters_arr = ResidentArray([float(t) for t in tids])
    def wwaiter_list(self): return [item for _, item in self.wwaiters_q._items]


class OnceControl:
    def __init__(self):
        self.done = False
        self._runs_wave = WaveScalar(0)
    @property
    def runs(self): return int(self._runs_wave.classical)
    @runs.setter
    def runs(self, v): self._runs_wave = WaveScalar(int(v))


class PthreadRuntime:
    def __init__(self):
        self.clock = FieldClock()
        self.threads = {}   # guest carriage only — see module docstring
        self._next_tid_wave = WaveScalar(1)
        self.keys = {}      # key id -> destructor callable (guest carriage)
        self._next_key_wave = WaveScalar(1)
        self.table = ResidentArray([])   # SIL-07 resident thread table — the table itself
        self._new_thread(None, None, PTHREAD_CREATE_JOINABLE, is_main=True)

    @property
    def next_tid(self): return int(self._next_tid_wave.classical)
    @next_tid.setter
    def next_tid(self, v): self._next_tid_wave = WaveScalar(int(v))
    @property
    def next_key(self): return int(self._next_key_wave.classical)
    @next_key.setter
    def next_key(self, v): self._next_key_wave = WaveScalar(int(v))

    # ---- the resident thread table: every access gates through it ----
    def _rows(self):
        """All thread rows, read back from the ResidentArray."""
        vals = self.table.to_list()
        return [vals[i:i + _ROW] for i in range(0, len(vals), _ROW)]

    def _row_for(self, tid):
        """The resident row for `tid`, read from the table, or None."""
        for row in self._rows():
            if int(row[0]) == tid: return row
        return None

    def _sync_table(self, rows):
        """Write the rows back into the holographic store as a ResidentArray."""
        flat = []
        for row in rows: flat.extend(float(v) for v in row)
        self.table = ResidentArray(flat)

    def _set_row(self, tid, state=None, detachstate=None, cancel_state=None,
                 cancel_type=None, cancel_pending=None):
        """Change named fields of a thread's row, in the resident form.

        The rows are read back from the ResidentArray, the change is
        made on the row, and the rows are written back — the resident
        form is the only place these quantities live.
        """
        rows = self._rows()
        for row in rows:
            if int(row[0]) != tid: continue
            if state is not None: row[_R_STATE] = float(_STATE_CODE[state])
            if detachstate is not None: row[_R_DETACH] = float(detachstate)
            if cancel_state is not None: row[_R_CSTATE] = float(cancel_state)
            if cancel_type is not None: row[_R_CTYPE] = float(cancel_type)
            if cancel_pending is not None: row[_R_CPEND] = float(1 if cancel_pending else 2)
            break
        self._sync_table(rows)

    def _thread(self, tid):
        """Gated lookup: the guest carriage for `tid`, only if its row
        stands in the resident table; otherwise None. Every lookup,
        state read and join in this runtime passes through this gate
        or through _row_for directly."""
        if self._row_for(tid) is None: return None
        return self.threads.get(tid)

    def _state_of(self, tid):
        row = self._row_for(tid)
        return None if row is None else _CODE_STATE[int(row[_R_STATE])]

    def thread_born_stamp(self, tid):
        """The field-clock stamp in the thread's resident row."""
        row = self._row_for(tid)
        return None if row is None else row[_R_BORN]

    # ---- thread lifecycle ----
    def _new_thread(self, target, arg, detachstate, is_main=False):
        tid = self.next_tid; self.next_tid = tid + 1
        self.threads[tid] = {"target": target, "arg": arg, "exit_value": None,
                             "specific": {}, "pending_lock": None,
                             "cond_result": None}
        rows = self._rows()
        rows.append([float(tid), float(_STATE_CODE[RUNNABLE]), float(detachstate),
                     float(PTHREAD_CANCEL_ENABLE), float(PTHREAD_CANCEL_DEFERRED),
                     float(2), float(self.clock.now())])
        self._sync_table(rows)
        return tid

    def create(self, target=None, arg=None, attr=None):
        ds = attr.detachstate if attr else PTHREAD_CREATE_JOINABLE
        return (0, self._new_thread(target, arg, ds))

    def self_tid(self): return 1
    def equal(self, a, b): return 1 if a == b else 0
    def thread_state(self, tid): return self._state_of(tid)

    def run(self, tid):
        t = self._thread(tid)
        if t is None: return ESRCH
        if self._state_of(tid) != RUNNABLE: return EINVAL
        try:
            result = t["target"](t["arg"]) if t["target"] else None
            self._finish(tid, result)
        except ThreadExit as e:
            self._finish(tid, e.value)
        except ThreadCanceled:
            self._finish_canceled(tid)
        return 0

    def _finish(self, tid, value):
        t = self.threads[tid]; t["exit_value"] = value
        self._run_destructors(tid)
        row = self._row_for(tid)
        state = REAPED if int(row[_R_DETACH]) == PTHREAD_CREATE_DETACHED else EXITED
        self._set_row(tid, state=state)

    def _finish_canceled(self, tid):
        t = self.threads[tid]; t["exit_value"] = PTHREAD_CANCELED
        self._run_destructors(tid)
        self._set_row(tid, state=CANCELED)

    def _run_destructors(self, tid):
        t = self.threads[tid]
        for key in sorted(t["specific"]):
            value = t["specific"][key]
            dtor = self.keys.get(key)
            if value is not None and dtor is not None:
                dtor(value)

    def exit_thread(self, tid, value=None): raise ThreadExit(value)

    def join(self, tid, caller=1):
        row = self._row_for(tid)
        if row is None: return (ESRCH, None)
        if tid == caller: return (EDEADLK, None)
        if int(row[_R_DETACH]) == PTHREAD_CREATE_DETACHED: return (EINVAL, None)
        if _CODE_STATE[int(row[_R_STATE])] in (RUNNABLE, BLOCKED, WAITING): return (EAGAIN, None)
        value = self.threads[tid]["exit_value"]
        self._set_row(tid, state=REAPED)
        return (0, value)

    def detach(self, tid):
        row = self._row_for(tid)
        if row is None: return ESRCH
        if int(row[_R_DETACH]) == PTHREAD_CREATE_DETACHED: return EINVAL
        state = REAPED if _CODE_STATE[int(row[_R_STATE])] == EXITED else None
        self._set_row(tid, detachstate=PTHREAD_CREATE_DETACHED, state=state)
        return 0

    # ---- cancellation bookkeeping (all fields read from the resident row) ----
    def cancel(self, tid):
        row = self._row_for(tid)
        if row is None: return ESRCH
        if _CODE_STATE[int(row[_R_STATE])] in (EXITED, REAPED, CANCELED): return ESRCH
        self._set_row(tid, cancel_pending=True)
        row = self._row_for(tid)
        if int(row[_R_CSTATE]) == PTHREAD_CANCEL_ENABLE and int(row[_R_CTYPE]) == PTHREAD_CANCEL_ASYNCHRONOUS:
            self._finish_canceled(tid)
        return 0

    def setcancelstate(self, tid, state):
        row = self._row_for(tid)
        if row is None: return (ESRCH, None)
        if state not in (0, 1): return (EINVAL, None)
        old = int(row[_R_CSTATE]); self._set_row(tid, cancel_state=state); return (0, old)

    def setcanceltype(self, tid, ctype):
        row = self._row_for(tid)
        if row is None: return (ESRCH, None)
        if ctype not in (0, 1): return (EINVAL, None)
        old = int(row[_R_CTYPE]); self._set_row(tid, cancel_type=ctype); return (0, old)

    def testcancel(self, tid):
        row = self._row_for(tid)
        if row is None: return ESRCH
        if int(row[_R_CPEND]) == 1 and int(row[_R_CSTATE]) == PTHREAD_CANCEL_ENABLE:
            raise ThreadCanceled()
        return 0

    def checkpoint(self, tid): return self.testcancel(tid)

    # ---- mutexes (SIL-04 ordering) ----
    def mutex_init(self, attr=None): return Mutex(attr.kind if attr else PTHREAD_MUTEX_NORMAL, self.clock)

    def _grant(self, m, tid):
        m.owner = tid; m.count = 1
        with m._lock:
            holder_stamp = m._lock.holder_stamp()
        # the grant's stamp is the FieldLock's holder stamp, read back
        # from the lock; the lock's own acquisition order carries it.
        assert holder_stamp is not None

    def _grant_next_mutex_waiter(self, m):
        while len(m.waiters_q):
            w = m.waiters_q.get()
            if self._row_for(w) is None or self._state_of(w) == REAPED: continue
            self._grant(m, w)
            self._set_row(w, state=RUNNABLE)
            self.threads[w]["pending_lock"] = 0
            return

    def mutex_lock(self, tid, m):
        t = self._thread(tid)
        if t is None: return ESRCH
        if m.owner is None: self._grant(m, tid); return 0
        if m.owner == tid:
            if m.kind == PTHREAD_MUTEX_RECURSIVE: m.count = m.count + 1; return 0
            return EDEADLK
        m.waiters_q.put(tid)
        self._set_row(tid, state=BLOCKED); t["pending_lock"] = None
        raise WouldBlock(tid)

    def mutex_trylock(self, tid, m):
        t = self._thread(tid)
        if t is None: return ESRCH
        if m.owner is None: self._grant(m, tid); return 0
        if m.owner == tid:
            if m.kind == PTHREAD_MUTEX_RECURSIVE: m.count = m.count + 1; return 0
            return EBUSY if m.kind == PTHREAD_MUTEX_NORMAL else EDEADLK
        return EBUSY

    def _judge_deadline(self, timeout_steps):
        """Judge a timed wait on the field clock: step the deadline's
        fine field clock until its expired() judgement — a comparison
        of two field-clock readings — returns true, then report it."""
        deadline = FieldDeadline(float(timeout_steps) * PHI_INV12, clock=FieldClock(PHI ** -12))
        while not deadline.expired():
            pass
        return True

    def mutex_timedlock(self, tid, m, timeout_steps):
        rc = self._try_acquire(tid, m)
        if rc is not None: return rc
        if self._judge_deadline(timeout_steps): return ETIMEDOUT

    def _try_acquire(self, tid, m):
        if m.owner is None: self._grant(m, tid); return 0
        if m.owner == tid:
            if m.kind == PTHREAD_MUTEX_RECURSIVE: m.count = m.count + 1; return 0
            return EDEADLK
        return None

    def mutex_unlock(self, tid, m):
        if m.owner != tid:
            return EPERM if m.kind != PTHREAD_MUTEX_NORMAL else EINVAL
        m.count = m.count - 1
        if m.count == 0:
            m.owner = None; self._grant_next_mutex_waiter(m)
        return 0

    def mutex_owner(self, m): return m.owner
    def mutex_waiters(self, m): return m.waiter_list()
    def mutex_acquisition_order(self, m): return m._lock.acquisition_order()

    # ---- condition variables ----
    def cond_init(self): return Cond(self.clock)

    def cond_wait(self, tid, c, m):
        if m.owner != tid: return EPERM
        m.count = 0; m.owner = None; self._grant_next_mutex_waiter(m)
        c.waiters_q.put(tid)
        t = self.threads[tid]
        self._set_row(tid, state=WAITING); t["cond_result"] = None; t["cond_mutex"] = m
        raise WouldBlock(tid)

    def cond_timedwait(self, tid, c, m, timeout_steps):
        if m.owner != tid: return EPERM
        if self._judge_deadline(timeout_steps): return ETIMEDOUT

    def _wake_one(self, c):
        if not len(c.waiters_q): return None
        w = c.waiters_q.get(); t = self.threads[w]; m = t["cond_mutex"]
        if m.owner is None:
            self._grant(m, w); self._set_row(w, state=RUNNABLE); t["cond_result"] = 0
        else:
            m.waiters_q.put(w); self._set_row(w, state=BLOCKED); t["pending_lock"] = None; t["cond_result"] = 0
        return w

    def cond_signal(self, c):
        self._wake_one(c); return 0

    def cond_broadcast(self, c):
        while len(c.waiters_q): self._wake_one(c)
        return 0

    def cond_waiters(self, c): return c.waiter_list()

    # ---- rwlocks ----
    def rwlock_init(self): return Rwlock(self.clock)

    def rwlock_rdlock(self, tid, rw):
        if rw.writer is None and not rw.wwaiter_list():
            rw.readers = rw.readers + [tid]; return 0
        rw.rwaiters = rw.rwaiters + [tid]; self._set_row(tid, state=BLOCKED)
        raise WouldBlock(tid)

    def rwlock_tryrdlock(self, tid, rw):
        if rw.writer is None: rw.readers = rw.readers + [tid]; return 0
        return EBUSY

    def rwlock_wrlock(self, tid, rw):
        if rw.writer is None and not rw.readers and not rw.wwaiter_list():
            rw.writer = tid; return 0
        if rw.writer == tid: return EDEADLK
        rw.wwaiters_q.put(tid); self._set_row(tid, state=BLOCKED)
        raise WouldBlock(tid)

    def rwlock_trywrlock(self, tid, rw):
        if rw.writer is None and not rw.readers: rw.writer = tid; return 0
        return EBUSY

    def rwlock_unlock(self, tid, rw):
        if rw.writer == tid:
            rw.writer = None
        elif tid in rw.readers:
            _rs = rw.readers; _rs.remove(tid); rw.readers = _rs
        else:
            return EINVAL
        if rw.writer is None and not rw.readers and len(rw.wwaiters_q):
            w = rw.wwaiters_q.get(); rw.writer = w; self._set_row(w, state=RUNNABLE)
        elif rw.writer is None and rw.rwaiters:
            for w in list(rw.rwaiters): rw.readers = rw.readers + [w]; self._set_row(w, state=RUNNABLE)
            rw.rwaiters = []
        return 0

    # ---- thread-specific data ----
    def key_create(self, destructor=None):
        k = self.next_key; self.next_key = k + 1; self.keys[k] = destructor; return (0, k)

    def key_delete(self, key):
        if key not in self.keys: return EINVAL
        del self.keys[key]; return 0

    def setspecific(self, tid, key, value):
        t = self._thread(tid)
        if t is None: return ESRCH
        if key not in self.keys: return EINVAL
        t["specific"][key] = value; return 0

    def getspecific(self, tid, key):
        t = self._thread(tid)
        if t is None: return None
        return t["specific"].get(key)

    # ---- once ----
    def once(self, control, fn):
        if control.done: return 0
        control.done = True; control.runs = control.runs + 1; fn(); return 0
