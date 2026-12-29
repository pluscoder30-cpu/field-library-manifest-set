import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""PREEMPT_RT surface - converted, field form, from the linux-kernel tree (ride).
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
Ride: PREEMPT_RT is merged into mainline Linux; its source is the Linux kernel tree fetched once at board P-001 (linux-kernel's intake, linux-6.11). One intake, counted once; this record names the P-001 linux-kernel intake as its source tree. The converted surface is drawn from kernel/sched/rt.c, kernel/locking/rtmutex.c + rtmutex_api.c + include/linux/rtmutex.h, kernel/irq/manage.c, kernel/trace/trace_sched_wakeup.c, and Documentation/locking/rt-mutex.rst in that tree.
Roads: SIL-12 priorities, quanta and latency figures are WaveScalars; SIL-07 waiter queues are ResidentArrays held resident, ordered by SIL-04 field stamps (FieldStampQueue discipline: stamp taken at enqueue on the shared fine field clock, handed out in stamp order among priority equals); SIL-04 each rtmutex carries a FieldLock whose holder stamp records ownership transfers; SIL-01 wakeup records are stamped on the field clock; SIL-03 wakeup deadlines are FieldDeadline budgets in fine field-clock steps; SIL-02 tasks, mutexes and IRQ threads stand in the ResidentInstanceStore.
Boundary: the documented RT scheduling/locking surface in field form - the kernel's own scheduler machinery is upstream's and is named as the boundary.
"""
from sil01_host_clock import FIELD_CLOCK_FINE, FieldClock
from sil02_cache_expiry import ResidentInstanceStore
from sil03_sleep_pacing import FieldDeadline, field_wait_steps
from sil04_thread_lock import FieldLock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

MAX_RT_PRIO = 100
DEFAULT_IRQ_PRIO = 50
RR_QUANTUM = 3

def valid_rt_prio(p):
    return 1 <= p <= MAX_RT_PRIO - 1

class Task:
    def __init__(self, tid, name, prio, policy, seq):
        self.id = tid; self.name = name; self._prio = WaveScalar(prio)
        self.policy = policy; self.seq = seq; self.runnable = True
        self._runtime = WaveScalar(0); self._quantum = WaveScalar(RR_QUANTUM)
        self.blocked_on = None
    @property
    def base_prio(self): return int(self._prio.classical)
    @property
    def runtime(self): return int(self._runtime.classical)
    @runtime.setter
    def runtime(self, v): self._runtime = WaveScalar(v)
    @property
    def quantum_left(self): return int(self._quantum.classical)
    @quantum_left.setter
    def quantum_left(self, v): self._quantum = WaveScalar(v)

class RtMutex:
    def __init__(self, name, clock):
        self.name = name; self.owner = None
        self._lock = FieldLock(clock=clock); self.holder_stamps = []
        self._waiters = ResidentArray([])  # task ids, resident; order resolved by field stamps
        self._stamps = {}
    def waiter_names(self, by_id):
        return [by_id[int(i)].name for i in self._waiters.to_list()]
    def add_waiter(self, tid, stamp):
        vals = self._waiters.to_list(); vals.append(float(tid))
        self._waiters = ResidentArray(vals); self._stamps[tid] = stamp
    def remove_waiter(self, tid):
        vals = [v for v in self._waiters.to_list() if int(v) != tid]
        self._waiters = ResidentArray(vals); self._stamps.pop(tid, None)
    def stamp_of(self, tid): return self._stamps[tid]
    def has_waiters(self): return len(self._waiters) > 0

class RTSystem:
    def __init__(self):
        self.tasks = {}; self.mutexes = {}; self.irqs = {}; self._by_id = {}
        self._tid = 1; self._seq = 1
        self._clock = FieldClock()
        self._store = ResidentInstanceStore()
        self._lat = {"count": WaveScalar(0), "last": WaveScalar(0),
                     "max": WaveScalar(0), "total": WaveScalar(0)}
        self._wakeup_stamps = ResidentArray([])
    # --- RT scheduling surface ---
    def create_task(self, name, prio, policy="FIFO"):
        if not valid_rt_prio(prio): raise ValueError("RT priority out of range 1..99")
        if policy not in ("FIFO", "RR"): raise ValueError("RT policy must be FIFO or RR")
        t = Task(self._tid, name, prio, policy, self._seq)
        self.tasks[name] = t; self._by_id[t.id] = t; self._store.register(name, t); self._tid += 1; self._seq += 1
        return t
    def set_runnable(self, name, runnable):
        self.tasks[name].runnable = bool(runnable)
    def effective_prio(self, name, _seen=None):
        t = self.tasks[name]; best = t.base_prio; _seen = _seen or set()
        if name in _seen: return best
        _seen = _seen | {name}
        for m in self.mutexes.values():
            if m.owner == name:
                for w in m.waiter_names(self._by_id):
                    best = max(best, self.effective_prio(w, _seen))
        return best
    def _waiter_order(self, m):
        names = m.waiter_names(self._by_id)
        return sorted(names, key=lambda w: (-self.effective_prio(w), m.stamp_of(self.tasks[w].id)))
    def schedule_pick(self):
        cand = [t for t in self.tasks.values() if t.runnable and t.blocked_on is None]
        if not cand: return None
        cand.sort(key=lambda t: (-self.effective_prio(t.name), t.seq))
        return cand[0].name
    def tick(self):
        name = self.schedule_pick()
        if name is None: return None
        t = self.tasks[name]; t.runtime = t.runtime + 1
        if t.policy == "RR":
            t.quantum_left = t.quantum_left - 1
            if t.quantum_left == 0:
                t.quantum_left = RR_QUANTUM; t.seq = self._seq; self._seq += 1
        return name
    # --- rtmutex / PI surface ---
    def new_mutex(self, name):
        m = RtMutex(name, self._clock); self.mutexes[name] = m
        self._store.register(name, m); return m
    def mutex_acquire(self, mname, tname):
        m = self.mutexes[mname]
        if m.owner == tname: return "EDEADLK"
        if m.owner is None:
            with m._lock:
                m.holder_stamps.append(m._lock.holder_stamp())
            m.owner = tname; return "acquired"
        if tname not in m.waiter_names(self._by_id):
            m.add_waiter(self.tasks[tname].id, FIELD_CLOCK_FINE.now())
        self.tasks[tname].blocked_on = mname; return "waiting"
    def mutex_release(self, mname, tname):
        m = self.mutexes[mname]
        if m.owner != tname: return "EPERM"
        if not m.has_waiters():
            m.owner = None; return None
        nxt = self._waiter_order(m)[0]
        m.remove_waiter(self.tasks[nxt].id); self.tasks[nxt].blocked_on = None
        with m._lock:
            m.holder_stamps.append(m._lock.holder_stamp())
        m.owner = nxt; return nxt
    def mutex_owner(self, mname): return self.mutexes[mname].owner
    def mutex_waiters(self, mname): return self._waiter_order(self.mutexes[mname])
    def mutex_has_waiters(self, mname): return self.mutexes[mname].has_waiters()
    # --- threaded IRQ surface ---
    def register_irq(self, name, prio=DEFAULT_IRQ_PRIO):
        if not valid_rt_prio(prio): raise ValueError("IRQ thread priority out of range 1..99")
        irq = {"name": name, "prio": prio, "policy": "FIFO",
               "pending": WaveScalar(0), "handled": WaveScalar(0), "thread_state": "sleeping"}
        self.irqs[name] = irq
        return {"name": name, "prio": prio, "policy": "FIFO", "pending": 0, "handled": 0, "thread_state": "sleeping"}
    def raise_irq(self, name):
        irq = self.irqs[name]
        irq["pending"] = WaveScalar(int(irq["pending"].classical) + 1); irq["thread_state"] = "runnable"
        return int(irq["pending"].classical)
    def run_irq_thread(self, name):
        irq = self.irqs[name]
        irq["handled"] = WaveScalar(int(irq["handled"].classical) + int(irq["pending"].classical))
        irq["pending"] = WaveScalar(0); irq["thread_state"] = "sleeping"
        return int(irq["handled"].classical)
    def irq_info(self, name):
        irq = self.irqs[name]
        return {"name": name, "prio": irq["prio"], "policy": irq["policy"],
                "pending": int(irq["pending"].classical), "handled": int(irq["handled"].classical),
                "thread_state": irq["thread_state"]}
    # --- wakeup latency surface ---
    def record_wakeup(self, name, slept_tick, wake_tick):
        lat = WaveScalar(wake_tick - slept_tick)
        vals = self._wakeup_stamps.to_list(); vals.append(FIELD_CLOCK_FINE.now())
        self._wakeup_stamps = ResidentArray(vals)
        self._lat["count"] = WaveScalar(int(self._lat["count"].classical) + 1)
        self._lat["last"] = lat
        self._lat["total"] = WaveScalar(int(self._lat["total"].classical) + int(lat.classical))
        if int(lat.classical) > int(self._lat["max"].classical): self._lat["max"] = lat
        return int(lat.classical)
    def latency_stats(self): return {k: int(v.classical) for k, v in self._lat.items()}
    def wakeup_deadline_exceeded(self, budget):
        deadline = FieldDeadline(budget=field_wait_steps(float(budget)))
        return field_wait_steps(float(int(self._lat["max"].classical))) > deadline.budget

def new_system(): return RTSystem()
