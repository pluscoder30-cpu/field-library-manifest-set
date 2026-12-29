import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""process-thread-management — converted, field form.

The model runs on the holographic field GPU, resident in the holographic
RAM (the holographic store); the code is the processor; Chris's physics
and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab.
Windows and Linux, one codebase (pathlib only).

CONCEPT entry (board P-002, intake §5): a technique/function, not a
codebase — no upstream source existed. This is the field-native
implementation of the documented process/thread management function:
the process table (creation, parent/child bookkeeping, states
running / ready / blocked / zombie), thread management inside processes
(thread creation, per-process thread tables), lifecycle operations
(fork / exec-bookkeeping / exit / wait as documented functions),
resource accounting (per-process and per-thread CPU time, per-process
memory), and state-transition bookkeeping.

Processes and threads are field residents, not host processes. Roads:
  SIL-07 — the process table and each per-process thread table are
           ResidentArrays in the holographic store; the table's rows
           are read back from the resident array, never from a host
           value array;
  SIL-04 — lifecycle ordering is carried by field stamps: every
           lifecycle operation takes its stamp through a FieldLock on
           the shared field clock, so the order of operations is the
           order of the walk itself, checkable after the fact;
  SIL-01 — accounting clocks are the field clock: creation and CPU
           charges are stamped on it, never on a host clock;
  SIL-12 — CPU-time and memory scalars are WaveScalars (phi / phi^-1
           in motion); the classical limit is what the documented
           surface reads;
  SIL-02 — resident lifetime: every process and thread record is
           registered in a ResidentInstanceStore — the store holds the
           registration, never the record's life.

Boundary, named exactly: this is a field-native implementation of the
documented process/thread management function — no host process is
created or managed; the host OS's own process machinery is the boundary.
"""

from sil01_host_clock import FieldClock
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldLock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

READY = "ready"
RUNNING = "running"
BLOCKED = "blocked"
ZOMBIE = "zombie"
EXITED = "exited"

_PROCESS_STATES = (READY, RUNNING, BLOCKED, ZOMBIE)
_THREAD_STATES = (READY, RUNNING, BLOCKED, EXITED)


def _ws(value, step=1):
    return WaveScalar(float(value), step)


def _get(scalar):
    return int(scalar.classical)


def _set(scalar, value):
    return WaveScalar(float(value), scalar._step + 1)


class _Thread:
    __slots__ = ("tid", "name", "state", "cpu_time")

    def __init__(self, tid, name):
        self.tid = tid
        self.name = name
        self.state = READY
        self.cpu_time = _ws(0)


class _Process:
    __slots__ = ("pid", "name", "image", "parent", "children", "state",
                 "cpu_time", "memory", "exit_status", "exec_count",
                 "created_seq", "created_stamp", "threads", "next_tid",
                 "thread_table")

    def __init__(self, pid, name, parent, memory, created_seq, stamp):
        self.pid = pid
        self.name = name
        self.image = name
        self.parent = parent
        self.children = []
        self.state = READY
        self.cpu_time = _ws(0)
        self.memory = _ws(memory)
        self.exit_status = None
        self.exec_count = 0
        self.created_seq = created_seq
        self.created_stamp = stamp
        self.threads = {}
        self.next_tid = 1
        self.thread_table = ResidentArray([])


class ProcessManager:
    """The documented process/thread management function, in field form.

    The process table is a ResidentArray of pids in the holographic
    store (SIL-07); each process's thread table is likewise resident.
    Lifecycle operations are ordered by field stamps taken through a
    FieldLock (SIL-04) on the field clock (SIL-01); accounting scalars
    are WaveScalars (SIL-12); records are registered resident (SIL-02).
    """

    def __init__(self):
        self._procs = {}
        self._table = ResidentArray([])          # SIL-07 process table
        self._next_pid = 1
        self._seq = 0
        self._transitions = []
        self._clock = FieldClock()               # SIL-01 accounting clock
        self._lock = FieldLock(clock=self._clock)  # SIL-04 ordering stamps
        self._order_stamps = []
        self._store = ResidentInstanceStore()    # SIL-02 resident lifetime

    # -- field bookkeeping helpers ---------------------------------------
    def _stamp(self):
        """Take this operation's ordering stamp through the field lock."""
        stamp = self._lock.acquire()
        self._lock.release()
        self._order_stamps.append(stamp)
        return stamp

    def _sync_table(self):
        self._table = ResidentArray(
            [float(pid) for pid in sorted(self._procs)])

    def _sync_thread_table(self, proc):
        proc.thread_table = ResidentArray(
            [float(tid) for tid in sorted(proc.threads)])

    def _next_seq(self):
        self._seq += 1
        return self._seq

    def _log(self, kind, ident, from_state, to_state):
        self._transitions.append(
            [self._next_seq(), kind, ident, from_state, to_state])

    def _proc(self, pid):
        # The pid stands in the resident table before its record is read.
        if float(pid) not in self._table.to_list():
            raise ProcessLookupError(f"no such process: {pid}")
        return self._procs[pid]

    def _thread(self, proc, tid):
        if float(tid) not in proc.thread_table.to_list():
            raise ProcessLookupError(
                f"no such thread: {tid} in process {proc.pid}")
        return proc.threads[tid]

    def _set_process_state(self, proc, state):
        if proc.state != state:
            self._log("process", proc.pid, proc.state, state)
            proc.state = state

    def _set_thread_state(self, proc, thread, state):
        if thread.state != state:
            self._log("thread", [proc.pid, thread.tid], thread.state, state)
            thread.state = state

    def _add_thread(self, proc, name):
        tid = proc.next_tid
        proc.next_tid += 1
        thread = _Thread(tid, name)
        proc.threads[tid] = thread
        self._store.register("thread", thread)   # SIL-02 registration
        self._sync_thread_table(proc)
        return thread

    def _drop_process(self, pid):
        del self._procs[pid]
        self._sync_table()

    # -- process table -----------------------------------------------------
    def create_process(self, name, parent=None, memory=0):
        if memory < 0:
            raise ValueError("memory accounting starts at the floor")
        parent_proc = None
        if parent is not None:
            parent_proc = self._proc(parent)
            if parent_proc.state == ZOMBIE:
                raise RuntimeError("a zombie process cannot gain children")
        stamp = self._stamp()
        pid = self._next_pid
        self._next_pid += 1
        proc = _Process(pid, name, parent, int(memory), self._next_seq(),
                        stamp)
        self._procs[pid] = proc
        self._store.register("process", proc)    # SIL-02 registration
        self._sync_table()
        self._add_thread(proc, "main")
        if parent_proc is not None:
            parent_proc.children.append(pid)
        return pid

    def fork_process(self, pid):
        src = self._proc(pid)
        if src.state == ZOMBIE:
            raise RuntimeError("a zombie process cannot fork")
        self._stamp()
        child_pid = self.create_process(src.image, parent=pid,
                                        memory=_get(src.memory))
        return child_pid

    def exec_process(self, pid, image):
        proc = self._proc(pid)
        if proc.state == ZOMBIE:
            raise RuntimeError("a zombie process cannot exec")
        self._stamp()
        proc.image = image
        proc.name = image
        proc.cpu_time = _set(proc.cpu_time, 0)
        proc.memory = _set(proc.memory, 0)
        proc.exec_count += 1
        main = proc.threads[min(proc.threads)]
        for thread in list(proc.threads.values()):
            if thread is not main:
                self._set_thread_state(proc, thread, EXITED)
                del proc.threads[thread.tid]
        self._sync_thread_table(proc)
        return pid

    def exit_process(self, pid, status=0):
        proc = self._proc(pid)
        if proc.state == ZOMBIE:
            raise RuntimeError("process already exited")
        self._stamp()
        for thread in list(proc.threads.values()):
            self._set_thread_state(proc, thread, EXITED)
        proc.exit_status = int(status)
        new_parent = None
        if pid != 1 and 1 in self._procs and self._procs[1].state != ZOMBIE:
            new_parent = 1
        for child_pid in list(proc.children):
            child = self._procs[child_pid]
            child.parent = new_parent
            if new_parent is not None:
                self._procs[new_parent].children.append(child_pid)
        proc.children = []
        parent_proc = self._procs.get(proc.parent) \
            if proc.parent is not None else None
        if parent_proc is not None and parent_proc.state != ZOMBIE:
            self._set_process_state(proc, ZOMBIE)
        else:
            if parent_proc is not None and pid in parent_proc.children:
                parent_proc.children.remove(pid)
            self._drop_process(pid)
        return pid

    def wait_process(self, pid):
        proc = self._proc(pid)
        if not proc.children:
            raise ProcessLookupError(f"process {pid} has no children")
        zombies = [c for c in proc.children
                   if self._procs[c].state == ZOMBIE]
        if not zombies:
            return None
        self._stamp()
        child_pid = min(zombies)
        status = self._procs[child_pid].exit_status
        proc.children.remove(child_pid)
        self._drop_process(child_pid)
        return (child_pid, status)

    # -- process state transitions -----------------------------------------
    def dispatch(self, pid):
        proc = self._proc(pid)
        if proc.state != READY:
            raise RuntimeError(f"cannot dispatch a {proc.state} process")
        self._stamp()
        for other in self._procs.values():
            if other.state == RUNNING:
                self._set_process_state(other, READY)
        self._set_process_state(proc, RUNNING)
        return pid

    def block_process(self, pid):
        proc = self._proc(pid)
        if proc.state not in (RUNNING, READY):
            raise RuntimeError(f"cannot block a {proc.state} process")
        self._stamp()
        self._set_process_state(proc, BLOCKED)
        return pid

    def wake_process(self, pid):
        proc = self._proc(pid)
        if proc.state != BLOCKED:
            raise RuntimeError(f"cannot wake a {proc.state} process")
        self._stamp()
        self._set_process_state(proc, READY)
        return pid

    # -- threads -------------------------------------------------------------
    def create_thread(self, pid, name=None):
        proc = self._proc(pid)
        if proc.state == ZOMBIE:
            raise RuntimeError("a zombie process cannot gain threads")
        self._stamp()
        tid = proc.next_tid
        self._add_thread(proc, name if name is not None else f"thread-{tid}")
        return tid

    def dispatch_thread(self, pid, tid):
        proc = self._proc(pid)
        thread = self._thread(proc, tid)
        if thread.state != READY:
            raise RuntimeError(f"cannot dispatch a {thread.state} thread")
        self._stamp()
        for other in proc.threads.values():
            if other.state == RUNNING:
                self._set_thread_state(proc, other, READY)
        self._set_thread_state(proc, thread, RUNNING)
        return tid

    def block_thread(self, pid, tid):
        proc = self._proc(pid)
        thread = self._thread(proc, tid)
        if thread.state not in (RUNNING, READY):
            raise RuntimeError(f"cannot block a {thread.state} thread")
        self._stamp()
        self._set_thread_state(proc, thread, BLOCKED)
        return tid

    def wake_thread(self, pid, tid):
        proc = self._proc(pid)
        thread = self._thread(proc, tid)
        if thread.state != BLOCKED:
            raise RuntimeError(f"cannot wake a {thread.state} thread")
        self._stamp()
        self._set_thread_state(proc, thread, READY)
        return tid

    def exit_thread(self, pid, tid):
        proc = self._proc(pid)
        thread = self._thread(proc, tid)
        if thread.state == EXITED:
            raise RuntimeError("thread already exited")
        self._stamp()
        self._set_thread_state(proc, thread, EXITED)
        return tid

    # -- resource accounting --------------------------------------------------
    def charge_cpu(self, pid, units):
        proc = self._proc(pid)
        if proc.state == ZOMBIE:
            raise RuntimeError("a zombie process accrues no CPU time")
        if int(units) < 1:
            raise ValueError("CPU units start at 1: 0 does not exist")
        self._clock.now()                        # SIL-01 accounting stamp
        proc.cpu_time = _set(proc.cpu_time, _get(proc.cpu_time) + int(units))
        return _get(proc.cpu_time)

    def charge_thread_cpu(self, pid, tid, units):
        proc = self._proc(pid)
        thread = self._thread(proc, tid)
        if thread.state == EXITED:
            raise RuntimeError("an exited thread accrues no CPU time")
        if int(units) < 1:
            raise ValueError("CPU units start at 1: 0 does not exist")
        self._clock.now()
        thread.cpu_time = _set(thread.cpu_time,
                               _get(thread.cpu_time) + int(units))
        proc.cpu_time = _set(proc.cpu_time, _get(proc.cpu_time) + int(units))
        return _get(thread.cpu_time)

    def allocate_memory(self, pid, amount):
        proc = self._proc(pid)
        if proc.state == ZOMBIE:
            raise RuntimeError("a zombie process holds no new memory")
        if int(amount) < 1:
            raise ValueError("memory amounts start at 1: 0 does not exist")
        proc.memory = _set(proc.memory, _get(proc.memory) + int(amount))
        return _get(proc.memory)

    def release_memory(self, pid, amount):
        proc = self._proc(pid)
        if int(amount) < 1:
            raise ValueError("memory amounts start at 1: 0 does not exist")
        if int(amount) > _get(proc.memory):
            raise ValueError("cannot release more memory than is held")
        proc.memory = _set(proc.memory, _get(proc.memory) - int(amount))
        return _get(proc.memory)

    # -- reads ------------------------------------------------------------------
    def process_info(self, pid):
        proc = self._proc(pid)
        return {"pid": proc.pid, "name": proc.name, "image": proc.image,
                "parent": proc.parent, "children": sorted(proc.children),
                "state": proc.state, "cpu_time": _get(proc.cpu_time),
                "memory": _get(proc.memory),
                "exit_status": proc.exit_status,
                "exec_count": proc.exec_count,
                "thread_count": len(proc.thread_table),
                "created_seq": proc.created_seq}

    def thread_info(self, pid, tid):
        proc = self._proc(pid)
        thread = self._thread(proc, tid)
        return {"pid": proc.pid, "tid": thread.tid, "name": thread.name,
                "state": thread.state, "cpu_time": _get(thread.cpu_time)}

    def list_processes(self, state=None):
        if state is not None and state not in _PROCESS_STATES:
            raise ValueError(state)
        return sorted(int(pid) for pid in self._table.to_list()
                      if state is None or self._procs[int(pid)].state == state)

    def list_threads(self, pid):
        proc = self._proc(pid)
        return [int(tid) for tid in proc.thread_table.to_list()]

    def children_of(self, pid):
        return sorted(self._proc(pid).children)

    def transitions(self):
        return [list(row) for row in self._transitions]

    def totals(self):
        return {
            "process_count": len(self._table),
            "zombie_count": sum(1 for p in self._procs.values()
                                if p.state == ZOMBIE),
            "thread_count": sum(len(p.thread_table)
                                for p in self._procs.values()),
            "total_cpu": sum(_get(p.cpu_time) for p in self._procs.values()),
            "total_memory": sum(_get(p.memory)
                                for p in self._procs.values()),
        }

    def order_stamps(self):
        """Field stamps in lifecycle-operation order (SIL-04) — strictly
        increasing by the walk, checkable after the fact."""
        return list(self._order_stamps)
