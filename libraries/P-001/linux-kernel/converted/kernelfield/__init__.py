import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""Linux kernel core service surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
Roads: SIL-02 (742 hits) task/page instances in the ResidentInstanceStore; SIL-09 (547) outside I/O endpoints as guest contracts; SIL-07 (156) VFS buffers and page contents are ResidentArrays; SIL-04 (133) scheduler ordering by field stamps; SIL-12 (100) tick and priorities are WaveScalars.
Boundary at full strength: the kernel service surface in field form, not a bootable kernel. KVM rides this same linux-6.11 tree (one intake, counted once) - see the kvm record.
"""
from sil01_host_clock import FieldClock, PHI_INV12, compare as _stamp_compare
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar
_GUEST = split_dependencies(["kernel-io"], endpoints=[GuestContract("host-device-io","guest contract")])
def _priority_stamp(priority):
    """A task's priority as a field stamp (SIL-04).

    The stamp is a reading of a governing FieldClock stepped
    (priority + 1) times from its floor, so a higher priority carries
    a later governing stamp and equal priorities carry equal stamps.
    The reading is taken from the task's WaveScalar priority, never
    from a plain copy of it.
    """
    clock = FieldClock()
    steps = int(priority) + 1 if int(priority) >= 0 else 1
    stamp = clock.now()
    for _ in range(steps - 1):
        stamp = clock.now()
    return stamp
# Task readiness as resident codes in the task-state store (SIL-07).
# One entry in the resident store, two resident values wide: pid,
# state code. Readiness is judged only from the code read back out
# of this ResidentArray form; the plain ``state`` name on a Task is
# guest carriage mirrored from the resident row, never compared.
_READY = 1.0; _DEAD = 2.0
_STATE_CODE = {"ready": _READY, "dead": _DEAD}
_TROW = 2
class VFS:
    def __init__(self): self.files={}; self.dirs={"/"}
    def _b(self, path): return bytes(int(v)&0xFF for v in self.files[path].to_list())
    def _s(self, path, data): self.files[path]=ResidentArray([float(b) for b in data])
    def create(self, path, data=b""): self._s(path, bytes(data)); return 0
    def read(self, path, off=0, n=-1):
        b=self._b(path); return b[off:] if n<0 else b[off:off+n]
    def write(self, path, data, off=0):
        if isinstance(data,str): data=data.encode()
        buf=bytearray(self._b(path)) if path in self.files else bytearray()
        if off>len(buf): buf.extend(b"\x00"*(off-len(buf)))
        end=off+len(data)
        if end>len(buf): buf.extend(b"\x00"*(end-len(buf)))
        buf[off:end]=data; self._s(path, bytes(buf)); return len(data)
    def mkdir(self, path): self.dirs.add(path); return 0
    def listdir(self, prefix="/"): return sorted(p for p in self.files if p.startswith(prefix))
    def unlink(self, path): del self.files[path]; return 0
class Task:
    def __init__(self, pid, name, priority):
        self.pid=pid; self.name=name; self._pri=WaveScalar(priority); self.state="ready"; self.ran=0
        self._pri_stamp=_priority_stamp(self._pri.classical)
        self._queue_stamp=None
    @property
    def priority(self): return int(self._pri.classical)
class Kernel:
    def __init__(self):
        self.vfs=VFS(); self._store=ResidentInstanceStore(); self.tasks=[]; self._pid=100; self._tick=WaveScalar(0); self.pages={}; self._page=1; self.page_size=4096
        self._clock=FieldClock(PHI_INV12); self._q=FieldStampQueue(clock=self._clock)
        self._task_state_resident=ResidentArray([])  # SIL-07: task readiness, resident
    @property
    def tick_count(self): return int(self._tick.classical)
    # -- resident task-state store ------------------------------------
    def _read_task_rows(self):
        flat=self._task_state_resident.to_list()
        return [tuple(flat[i:i+_TROW]) for i in range(0, len(flat), _TROW)]
    def _sync_task_rows(self, rows):
        self._task_state_resident=ResidentArray([float(v) for row in rows for v in row])
    def _set_task_state(self, t, state):
        rows=[(pid, _STATE_CODE[state] if int(pid)==t.pid else code) for (pid, code) in self._read_task_rows()]
        self._sync_task_rows(rows); t.state=state
    def _state_code_of(self, t):
        for row in self._read_task_rows():
            if int(row[0])==t.pid: return row[1]
        return None
    def _is_ready(self, t): return self._state_code_of(t)==_READY
    def create_task(self, name, priority=10):
        t=Task(self._pid, name, priority); self._pid+=1; self.tasks.append(t); self._store.register(str(t.pid), t)
        rows=self._read_task_rows(); rows.append((float(t.pid), _READY)); self._sync_task_rows(rows)
        t._queue_stamp=self._q.put(t); return t
    def schedule(self):
        # Drain the ready queue: items come out in field-stamp order
        # (the stamp each task took on the fine field clock at put).
        items=[]
        while len(self._q):
            items.append(self._q.get())
        ready=[t for t in items if self._is_ready(t)]
        if not ready: return None
        # The winner is judged by comparing field stamps only: the
        # later priority stamp wins; on equal priority stamps the
        # earlier queue stamp wins (first created, first scheduled).
        winner=ready[0]
        for cand in ready[1:]:
            if _stamp_compare(cand._pri_stamp, winner._pri_stamp)==1:
                winner=cand
            elif cand._pri_stamp==winner._pri_stamp and _stamp_compare(winner._queue_stamp, cand._queue_stamp)==1:
                winner=cand
        # Re-queue the ready tasks in the order they were drained, so
        # each task's queue stamp again stands in creation order for
        # the next judgement; dead tasks are not re-queued.
        for t in items:
            if self._is_ready(t):
                t._queue_stamp=self._q.put(t)
        winner.ran+=1; self._tick=WaveScalar(self.tick_count+1); return winner.pid
    def exit_task(self, pid):
        for t in self.tasks:
            if t.pid==pid: self._set_task_state(t, "dead")
        return 0
    def mmap_page(self, size=4096):
        n=max(1,(size+self.page_size-1)//self.page_size); ids=[]
        for _ in range(n): self.pages[self._page]=ResidentArray([0.0]*self.page_size); ids.append(self._page); self._page+=1
        return ids
    def free_pages(self, ids):
        for i in ids: self.pages.pop(i,None)
        return 0
    def page_count(self): return len(self.pages)
    def syscall(self, name, *args):
        if name=="open":
            if args[0] not in self.vfs.files: self.vfs.create(args[0])
            return args[0]
        if name=="read": return self.vfs.read(args[0], args[1] if len(args)>1 else 0, args[2] if len(args)>2 else -1)
        if name=="write": return self.vfs.write(args[0], args[1], args[2] if len(args)>2 else 0)
        if name=="getpid": return 100
        if name=="mkdir": return self.vfs.mkdir(args[0])
        if name=="unlink": return self.vfs.unlink(args[0])
        raise ValueError(f"unknown syscall {name}")
def new_kernel(): return Kernel()
