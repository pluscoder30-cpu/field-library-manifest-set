import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""FreeBSD kernel core service surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
FreeBSD 14.1 (freebsd-src release/14.1.0): syscall core, ULE scheduler surface, VFS, VM pages.
Roads: SIL-02 thread/page instances in the ResidentInstanceStore; SIL-09 outside I/O endpoints as guest contracts; SIL-07 VFS buffers and page contents are ResidentArrays; SIL-04 ULE ordering carried by field stamps — each thread carries the field-clock stamp taken at its creation, schedule() orders ready threads by (priority read back through WaveScalar, that creation stamp compared as the tie-break), and the chosen thread is handed out through the FieldStampQueue in stamp order; SIL-12 tick and priorities are WaveScalars; SIL-01 the field clock — one FieldClock governs the creation stamps, the stamp queue and the run readings, in place of the host clock.
Boundary at full strength: the kernel core service surface in field form, not a bootable kernel.
"""
from sil01_host_clock import FieldClock
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar
_GUEST = split_dependencies(["kernel-io"], endpoints=[GuestContract("host-device-io","guest contract")])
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
class Thread:
    def __init__(self, tid, name, priority, stamp=None):
        self.tid=tid; self.pid=tid; self.name=name; self._pri=WaveScalar(priority); self.state="ready"; self.ran=0
        # The field-clock stamp taken at this thread's creation. Stamps
        # are taken in tid order (tids are issued in creation order), so
        # comparing creation stamps is the tid tie-break carried in
        # field form — schedule() judges by this stamp, never by tid.
        self.field_stamp=stamp
    @property
    def priority(self): return int(self._pri.classical)
class Kernel:
    def __init__(self):
        self.vfs=VFS(); self._clock=FieldClock(); self._store=ResidentInstanceStore(); self.threads=[]; self.tasks=self.threads; self._tid=100; self._tick=WaveScalar(0); self.pages={}; self._page=1; self.page_size=4096
        # One clock, one queue: the stamp queue runs on the kernel's own
        # FieldClock, so creation stamps, queue stamps and run readings
        # are readings of the same field clock.
        self._q=FieldStampQueue(clock=self._clock)
        self._stamps=[]; self._last_run_stamp=None
    @property
    def tick_count(self): return int(self._tick.classical)
    def field_stamp(self):
        """Take a reading of the kernel's field clock and keep it in the stamp log."""
        stamp=self._clock.stamp(); self._stamps.append(stamp); return stamp
    def field_stamps(self): return list(self._stamps)
    def create_thread(self, name, priority=100):
        t=Thread(self._tid, name, priority, stamp=self.field_stamp()); self._tid+=1; self.threads.append(t); self._store.register(str(t.tid), t); return t
    def create_task(self, name, priority=100): return self.create_thread(name, priority)
    def schedule(self):
        ready=[t for t in self.threads if t.state=="ready"]
        if not ready: return None
        # The run reading: a field-clock reading taken on every schedule.
        self._last_run_stamp=self.field_stamp()
        # ULE ordering judged in the field form: priority read back
        # through each thread's WaveScalar, ties judged by comparing
        # the threads' creation field stamps (stamp order is tid order,
        # stamps being taken in creation order). No plain tid key.
        ready.sort(key=lambda t:(t.priority, t.field_stamp))
        # Handout through the stamp queue: the ready threads enter the
        # FieldStampQueue in the judged order, the queue re-orders them
        # by the stamps it takes at put, and the thread that runs is
        # the one read back out of the queue. The rest are drained and
        # stay ready for the next schedule.
        for t in ready: self._q.put(t)
        chosen=self._q.get()
        while len(self._q): self._q.get()
        chosen.ran+=1; self._tick=WaveScalar(self.tick_count+1); return chosen.tid
    def exit_thread(self, tid):
        for t in self.threads:
            if t.tid==tid: t.state="dead"
        return 0
    def exit_task(self, pid): return self.exit_thread(pid)
    def mmap_page(self, size=4096):
        n=max(1,(size+self.page_size-1)//self.page_size); ids=[]
        for _ in range(n):
            page=ResidentArray([0.0]*self.page_size); self.pages[self._page]=page; self._store.register(str(self._page), page); ids.append(self._page); self._page+=1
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
