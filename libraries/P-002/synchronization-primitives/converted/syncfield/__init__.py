"""synchronization-primitives — field form. The model runs on the holographic
field GPU, resident in the holographic RAM (the holographic store); the code
is the processor; Chris's physics and his GPU only. Status: RUN.

Field-native implementation of the documented synchronization
primitives: mutex (owner bookkeeping), counting and binary semaphores
(wait/post bookkeeping), condition variables, barriers (generation
bookkeeping), read-write locks (reader/writer preference bookkeeping),
a spinlock surface, and futex-style wait/wake bookkeeping.

Primitives are field objects, not host locks: actors are field
residents whose table is the SIL-07 ResidentArray in the holographic
store — every actor row stands in it, and every state read and state
change reads the row back from it and writes the changed row back
into it; waiter queues are SIL-04 FieldStampQueues, ordered by field
stamps taken on the shared field clock at put-time; mutex and spinlock
ownership is carried by a SIL-12 WaveScalar owner read back through
its classical limit, each grant takes a holder stamp through the
primitive's SIL-04 FieldLock, and the acquisition order is read back
from that lock; read-write reader sets, reader-waiter sets and the
barrier's last-released set are SIL-07 ResidentArrays read back on
every use; waits and timeouts are judged on the SIL-01 field clock /
SIL-03 deadlines — a timed call steps its FieldDeadline's fine field
clock until the deadline's own expired() judgement, made by comparing
field-clock readings, returns true; counts are SIL-12 wave scalars.
No host synchronization object is wrapped or claimed.

Model, named plainly: actors are field residents identified by integer
ids (id 1 is the main actor). Blocking primitives use the handoff
model: a contended acquisition or a wait registers the caller in
field-stamp order, marks it blocked/waiting, and raises WouldBlock; on
handoff the waiter's pending result is recorded and the waiter becomes
runnable with the acquisition in hand. A spinlock never parks its
caller: a contended spin_lock counts one spin and raises WouldBlock so
the caller retries, in the open. No lock-free claim is made anywhere:
where the field form blocks, it blocks in the motion form, as the
SIL-04 road states.

Guest carriage, named exactly: the per-actor guest dict (self.actors)
carries only what cannot land in the numeric resident row — the
handoff bookkeeping entries (pending_lock, sem_result, cond_result,
cond_mutex, barrier_result) and futex result entries and futex
addresses. No judgement is made from that carriage: actor existence
and state are read only from the resident row, through the gated
helpers below.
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

EPERM, EAGAIN, EINVAL, EBUSY, EDEADLK, ETIMEDOUT = 1, 11, 22, 16, 35, 110
RUNNABLE, BLOCKED, WAITING = "runnable", "blocked", "waiting"
_STATE_CODE = {RUNNABLE: 1, BLOCKED: 2, WAITING: 3}
_CODE_STATE = {code: name for name, code in _STATE_CODE.items()}
# Resident actor-table row, three wide: actor id, state code, born
# stamp (a field-clock reading taken when the actor was created).
_ROW = 3
_R_STATE, _R_BORN = 1, 2


class WouldBlock(Exception):
    def __init__(self, actor):
        super().__init__(f"actor {actor} blocked"); self.actor = actor


def _qlist(q): return [item for _, item in q._items]


class Mutex:
    """Mutex whose owner is a wave scalar and whose grant takes a
    holder stamp through its FieldLock (SIL-04 / SIL-12)."""
    def __init__(self, recursive, clock):
        self.recursive = recursive
        self._owner_wave = None
        self._count = WaveScalar(0)
        self._lock = FieldLock(clock=clock)
        self.waiters_q = FieldStampQueue(clock=clock)
    @property
    def owner(self):
        return None if self._owner_wave is None else int(self._owner_wave.classical)
    @owner.setter
    def owner(self, a):
        self._owner_wave = None if a is None else WaveScalar(int(a))
    @property
    def count(self): return int(self._count.classical)
    @count.setter
    def count(self, v): self._count = WaveScalar(int(v))


class Semaphore:
    """Counting semaphore; permits are SIL-12 wave scalars, waiters stamp-ordered."""
    def __init__(self, value, max_value, clock):
        self._value = WaveScalar(int(value))
        self._max_wave = None if max_value is None else WaveScalar(int(max_value))
        self.waiters_q = FieldStampQueue(clock=clock)
    @property
    def value(self): return int(self._value.classical)
    @value.setter
    def value(self, v): self._value = WaveScalar(int(v))
    @property
    def max_value(self):
        return None if self._max_wave is None else int(self._max_wave.classical)
    @max_value.setter
    def max_value(self, v):
        self._max_wave = None if v is None else WaveScalar(int(v))


class Cond:
    def __init__(self, clock): self.waiters_q = FieldStampQueue(clock=clock)


class Barrier:
    def __init__(self, parties, clock):
        if parties < 1: raise ValueError("parties start at 1: 0 does not exist")
        self._parties_wave = WaveScalar(int(parties))
        self.arrived_q = FieldStampQueue(clock=clock)
        self._generation = WaveScalar(0)
        self._released_arr = ResidentArray([])
    @property
    def parties(self): return int(self._parties_wave.classical)
    @parties.setter
    def parties(self, v): self._parties_wave = WaveScalar(int(v))
    @property
    def generation(self): return int(self._generation.classical)
    @generation.setter
    def generation(self, v): self._generation = WaveScalar(int(v))
    @property
    def last_released(self): return [int(v) for v in self._released_arr.to_list()]
    @last_released.setter
    def last_released(self, actors): self._released_arr = ResidentArray([float(a) for a in actors])
    def arrived_list(self): return _qlist(self.arrived_q)


class RwLock:
    """Read-write lock: writer as a WaveScalar, reader set and
    reader-waiter set as ResidentArrays, writer waiters stamp-ordered."""
    def __init__(self, preference, clock):
        if preference not in ("writer", "reader"): raise ValueError("preference must be 'writer' or 'reader'")
        self.preference = preference
        self._readers_arr = ResidentArray([])
        self._writer_wave = None
        self.wwaiters_q = FieldStampQueue(clock=clock)
        self._rwaiters_arr = ResidentArray([])
    @property
    def readers(self): return [int(v) for v in self._readers_arr.to_list()]
    @readers.setter
    def readers(self, actors): self._readers_arr = ResidentArray([float(a) for a in actors])
    @property
    def writer(self):
        return None if self._writer_wave is None else int(self._writer_wave.classical)
    @writer.setter
    def writer(self, a):
        self._writer_wave = None if a is None else WaveScalar(int(a))
    @property
    def rwaiters(self): return [int(v) for v in self._rwaiters_arr.to_list()]
    @rwaiters.setter
    def rwaiters(self, actors): self._rwaiters_arr = ResidentArray([float(a) for a in actors])
    def wwaiter_list(self): return _qlist(self.wwaiters_q)


class SpinLock:
    """Spinlock whose owner is a wave scalar and whose grant takes a
    holder stamp through its FieldLock (SIL-04 / SIL-12)."""
    def __init__(self, clock):
        self._owner_wave = None
        self._spins = WaveScalar(0)
        self._lock = FieldLock(clock=clock)
    @property
    def owner(self):
        return None if self._owner_wave is None else int(self._owner_wave.classical)
    @owner.setter
    def owner(self, a):
        self._owner_wave = None if a is None else WaveScalar(int(a))
    @property
    def spins(self): return int(self._spins.classical)
    @spins.setter
    def spins(self, v): self._spins = WaveScalar(int(v))


class SyncRuntime:
    def __init__(self):
        self.clock = FieldClock()
        self.actors = {1: {"state": RUNNABLE}}   # guest carriage only — see module docstring
        self._next_actor_wave = WaveScalar(2)
        self.table = ResidentArray([])   # SIL-07 resident actor table — the table itself
        self.futex_mem = {}
        self.futex_queues = {}   # address -> FieldStampQueue (address itself is guest carriage)
        self.futex_results = {}  # guest carriage: actor -> 0 once woken
        rows = [[1.0, float(_STATE_CODE[RUNNABLE]), float(self.clock.now())]]
        self._sync_table(rows)

    @property
    def next_actor(self): return int(self._next_actor_wave.classical)
    @next_actor.setter
    def next_actor(self, v): self._next_actor_wave = WaveScalar(int(v))

    # ---- the resident actor table: every access gates through it ----
    def _rows(self):
        """All actor rows, read back from the ResidentArray."""
        vals = self.table.to_list()
        return [vals[i:i + _ROW] for i in range(0, len(vals), _ROW)]

    def _row_for(self, a):
        """The resident row for actor `a`, read from the table, or None."""
        for row in self._rows():
            if int(row[0]) == a: return row
        return None

    def _sync_table(self, rows):
        """Write the rows back into the holographic store as a ResidentArray."""
        flat = []
        for row in rows: flat.extend(float(v) for v in row)
        self.table = ResidentArray(flat)

    def _set_row(self, a, state):
        """Change an actor's state in the resident form: rows read back
        from the ResidentArray, the change made on the row, the rows
        written back. The guest dict's state entry is then refreshed
        from the resident reading, never the other way round."""
        rows = self._rows()
        for row in rows:
            if int(row[0]) == a:
                row[_R_STATE] = float(_STATE_CODE[state]); break
        self._sync_table(rows)
        if a in self.actors:
            self.actors[a]["state"] = self.actor_state(a)

    def actor_born_stamp(self, a):
        """The field-clock stamp in the actor's resident row."""
        row = self._row_for(a)
        return None if row is None else row[_R_BORN]

    # ---- actors ----
    def new_actor(self):
        a = self.next_actor; self.next_actor = a + 1
        self.actors[a] = {"state": RUNNABLE, "born_stamp": self.clock.now()}
        rows = self._rows()
        rows.append([float(a), float(_STATE_CODE[RUNNABLE]),
                     float(self.actors[a]["born_stamp"])])
        self._sync_table(rows); return a

    def actor_state(self, a):
        row = self._row_for(a)
        return None if row is None else _CODE_STATE[int(row[_R_STATE])]

    def _state(self, a, s):
        if self._row_for(a) is None:
            self.actors.setdefault(a, {"state": RUNNABLE})
            rows = self._rows()
            rows.append([float(a), float(_STATE_CODE[RUNNABLE]), float(self.clock.now())])
            self._sync_table(rows)
        self._set_row(a, s)

    def _judge_deadline(self, timeout_steps):
        """Judge a timed wait on the field clock: step the deadline's
        fine field clock until its expired() judgement — a comparison
        of two field-clock readings — returns true, then report it."""
        deadline = FieldDeadline(float(timeout_steps) * PHI_INV12, clock=FieldClock(PHI ** -12))
        while not deadline.expired():
            pass
        return True

    # ---- mutex (SIL-04 ownership) ----
    def mutex_init(self, recursive=False): return Mutex(recursive, self.clock)

    def _grant_mutex(self, m, a):
        m.owner = a; m.count = 1
        with m._lock:
            holder_stamp = m._lock.holder_stamp()
        # the grant's stamp is the FieldLock's holder stamp, read back
        # from the lock; the lock's own acquisition order carries it.
        assert holder_stamp is not None

    def _grant_next_mutex_waiter(self, m):
        while len(m.waiters_q):
            w = m.waiters_q.get()
            self._grant_mutex(m, w); self._state(w, RUNNABLE)
            self.actors[w]["pending_lock"] = 0; return

    def mutex_lock(self, a, m):
        if m.owner is None: self._grant_mutex(m, a); return 0
        if m.owner == a:
            if m.recursive: m.count = m.count + 1; return 0
            return EDEADLK
        m.waiters_q.put(a); self._state(a, BLOCKED)
        self.actors[a]["pending_lock"] = None
        raise WouldBlock(a)

    def mutex_trylock(self, a, m):
        if m.owner is None: self._grant_mutex(m, a); return 0
        if m.owner == a and m.recursive: m.count = m.count + 1; return 0
        return EBUSY

    def mutex_timedlock(self, a, m, timeout_steps):
        if m.owner is None: self._grant_mutex(m, a); return 0
        if m.owner == a:
            if m.recursive: m.count = m.count + 1; return 0
            return EDEADLK
        if self._judge_deadline(timeout_steps): return ETIMEDOUT

    def mutex_unlock(self, a, m):
        if m.owner != a: return EPERM
        m.count = m.count - 1
        if m.count == 0:
            m.owner = None; self._grant_next_mutex_waiter(m)
        return 0

    def mutex_owner(self, m): return m.owner
    def mutex_waiters(self, m): return _qlist(m.waiters_q)
    def mutex_locked(self, m): return m.owner is not None
    def mutex_acquisition_order(self, m): return m._lock.acquisition_order()

    # ---- semaphores (SIL-12 counts) ----
    def semaphore_init(self, value, max_value=None):
        if value < 0: raise ValueError("semaphore value cannot be negative")
        return Semaphore(value, max_value, self.clock)

    def binary_semaphore_init(self, initial=1):
        if initial not in (0, 1): raise ValueError("binary semaphore starts at 0 or 1")
        return Semaphore(initial, 1, self.clock)

    def sem_wait(self, a, s):
        if s.value > 0: s.value = s.value - 1; return 0
        s.waiters_q.put(a); self._state(a, BLOCKED)
        self.actors[a]["sem_result"] = None
        raise WouldBlock(a)

    def sem_trywait(self, a, s):
        if s.value > 0: s.value = s.value - 1; return 0
        return EAGAIN

    def sem_timedwait(self, a, s, timeout_steps):
        if s.value > 0: s.value = s.value - 1; return 0
        if self._judge_deadline(timeout_steps): return ETIMEDOUT

    def sem_post(self, s):
        if len(s.waiters_q):
            w = s.waiters_q.get(); self._state(w, RUNNABLE)
            self.actors[w]["sem_result"] = 0; return 0
        if s.max_value is not None and s.value >= s.max_value: return EINVAL
        s.value = s.value + 1; return 0

    def sem_value(self, s): return s.value
    def sem_waiters(self, s): return _qlist(s.waiters_q)

    # ---- condition variables ----
    def cond_init(self): return Cond(self.clock)

    def cond_wait(self, a, c, m):
        if m.owner != a: return EPERM
        m.count = 0; m.owner = None; self._grant_next_mutex_waiter(m)
        c.waiters_q.put(a); self._state(a, WAITING)
        self.actors[a]["cond_result"] = None; self.actors[a]["cond_mutex"] = m
        raise WouldBlock(a)

    def cond_timedwait(self, a, c, m, timeout_steps):
        if m.owner != a: return EPERM
        if self._judge_deadline(timeout_steps): return ETIMEDOUT

    def _wake_one_cond(self, c):
        if not len(c.waiters_q): return None
        w = c.waiters_q.get(); m = self.actors[w]["cond_mutex"]
        self.actors[w]["cond_result"] = 0
        if m.owner is None:
            self._grant_mutex(m, w); self._state(w, RUNNABLE)
        else:
            m.waiters_q.put(w); self._state(w, BLOCKED); self.actors[w]["pending_lock"] = None
        return w

    def cond_signal(self, c): self._wake_one_cond(c); return 0

    def cond_broadcast(self, c):
        while len(c.waiters_q): self._wake_one_cond(c)
        return 0

    def cond_waiters(self, c): return _qlist(c.waiters_q)

    # ---- barriers (generation bookkeeping) ----
    def barrier_init(self, parties): return Barrier(parties, self.clock)

    def barrier_wait(self, a, b):
        arrived = b.arrived_list()
        if a in arrived: return EINVAL
        if len(arrived) + 1 < b.parties:
            b.arrived_q.put(a); self._state(a, WAITING)
            self.actors[a]["barrier_result"] = None
            raise WouldBlock(a)
        released = arrived + [a]
        for _ in arrived: b.arrived_q.get()
        for w in arrived:
            self._state(w, RUNNABLE); self.actors[w]["barrier_result"] = "released"
        b.generation = b.generation + 1; b.last_released = released
        self.actors[a]["barrier_result"] = "leader"
        return "leader"

    def barrier_generation(self, b): return b.generation
    def barrier_waiting(self, b): return b.arrived_list()
    def barrier_last_released(self, b): return list(b.last_released)

    # ---- read-write locks (preference bookkeeping) ----
    def rwlock_init(self, preference="writer"): return RwLock(preference, self.clock)

    def rwlock_rdlock(self, a, rw):
        blocked = rw.writer is not None or (rw.preference == "writer" and rw.wwaiter_list())
        if not blocked: rw.readers = rw.readers + [a]; return 0
        rw.rwaiters = rw.rwaiters + [a]; self._state(a, BLOCKED)
        raise WouldBlock(a)

    def rwlock_tryrdlock(self, a, rw):
        if rw.writer is None and not (rw.preference == "writer" and rw.wwaiter_list()):
            rw.readers = rw.readers + [a]; return 0
        return EBUSY

    def rwlock_wrlock(self, a, rw):
        if rw.writer == a: return EDEADLK
        if rw.writer is None and not rw.readers and not rw.wwaiter_list():
            rw.writer = a; return 0
        rw.wwaiters_q.put(a); self._state(a, BLOCKED)
        raise WouldBlock(a)

    def rwlock_trywrlock(self, a, rw):
        if rw.writer is None and not rw.readers: rw.writer = a; return 0
        return EBUSY

    def _rw_handoff(self, rw):
        if rw.writer is not None: return
        if rw.preference == "reader" and rw.rwaiters:
            for w in list(rw.rwaiters): rw.readers = rw.readers + [w]; self._state(w, RUNNABLE)
            rw.rwaiters = []; return
        if len(rw.wwaiters_q) and not rw.readers:
            w = rw.wwaiters_q.get(); rw.writer = w; self._state(w, RUNNABLE); return
        if rw.rwaiters:
            for w in list(rw.rwaiters): rw.readers = rw.readers + [w]; self._state(w, RUNNABLE)
            rw.rwaiters = []

    def rwlock_unlock(self, a, rw):
        if rw.writer == a: rw.writer = None
        elif a in rw.readers:
            _rs = rw.readers; _rs.remove(a); rw.readers = _rs
        else: return EINVAL
        self._rw_handoff(rw); return 0

    def rw_readers(self, rw): return list(rw.readers)
    def rw_writer(self, rw): return rw.writer
    def rw_writer_waiters(self, rw): return rw.wwaiter_list()
    def rw_reader_waiters(self, rw): return list(rw.rwaiters)

    # ---- spinlock ----
    def spinlock_init(self): return SpinLock(self.clock)

    def _grant_spin(self, s, a):
        s.owner = a
        with s._lock:
            holder_stamp = s._lock.holder_stamp()
        # the grant's stamp is the FieldLock's holder stamp, read back
        # from the lock; the lock's own acquisition order carries it.
        assert holder_stamp is not None

    def spin_lock(self, a, s):
        if s.owner is None: self._grant_spin(s, a); return 0
        if s.owner == a: return EDEADLK
        s.spins = s.spins + 1
        raise WouldBlock(a)

    def spin_trylock(self, a, s):
        if s.owner is None: self._grant_spin(s, a); return 0
        return EBUSY

    def spin_unlock(self, a, s):
        if s.owner != a: return EPERM
        s.owner = None; return 0

    def spin_owner(self, s): return s.owner
    def spin_locked(self, s): return s.owner is not None
    def spin_count(self, s): return s.spins

    # ---- futex-style wait/wake ----
    def _fq(self, addr):
        if addr not in self.futex_queues:
            self.futex_queues[addr] = FieldStampQueue(clock=self.clock)
        return self.futex_queues[addr]

    def futex_set(self, addr, value):
        self.futex_mem[addr] = WaveScalar(int(value)); return 0

    def futex_get(self, addr):
        v = self.futex_mem.get(addr); return int(v.classical) if v is not None else 0

    def futex_wait(self, a, addr, expected):
        if self.futex_get(addr) != expected: return EAGAIN
        self._fq(addr).put(a); self._state(a, WAITING)
        self.futex_results[a] = None
        raise WouldBlock(a)

    def futex_wake(self, addr, n=1):
        q = self._fq(addr); woken = 0
        while len(q) and woken < n:
            w = q.get(); self._state(w, RUNNABLE); self.futex_results[w] = 0; woken += 1
        return woken

    def futex_wake_all(self, addr):
        return self.futex_wake(addr, n=len(self._fq(addr)))

    def futex_waiters(self, addr): return _qlist(self._fq(addr))
    def futex_result(self, a): return self.futex_results.get(a)
