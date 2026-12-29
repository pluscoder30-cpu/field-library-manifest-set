import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""XNU kernel core service surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
XNU (Apple, main tree, APSL-2.0 predominantly): Mach ports/messages, scheduler, VM map, BSD layer.
Roads: SIL-07 value arrays (page contents, file buffers, message payload bookkeeping) as ResidentArrays; SIL-04 port/message ordering by field stamps (FieldStampQueue); SIL-12 scalars (priorities, tick, message counters) as WaveScalars; SIL-02 task/thread/port/process/page instances in the ResidentInstanceStore; SIL-09 outside I/O endpoints as guest contracts.
Boundary at full strength: core service surface in field form - not a bootable kernel, not a Darwin port.
"""
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar
_GUEST = split_dependencies(["xnu-io"], endpoints=[GuestContract("host-device-io","guest contract")])
RIGHT_RECEIVE=1; RIGHT_SEND=2; RIGHT_SEND_ONCE=4
PAGE_SIZE=4096
def _bytes(arr): return bytes(int(v)&0xFF for v in arr.to_list())
def _arr(data): return ResidentArray([float(b) for b in bytes(data)])
class Message:
    def __init__(self, data, label=0, sender=None): self.data=bytes(data); self.label=label; self.sender=sender
class Port:
    def __init__(self, name): self.name=name; self.rights={"receive":1,"send":0,"send_once":0}; self.queue=FieldStampQueue(clock=FIELD_CLOCK_FINE); self.dead=False
class Task:
    def __init__(self, tid, name): self.tid=tid; self.id=tid; self.name=name; self.state="alive"; self.entries=[]; self.pages={}
class Thread:
    def __init__(self, tid, task_id, name, priority): self.tid=tid; self.id=tid; self.task_id=task_id; self.name=name; self._pri=WaveScalar(priority); self.state="ready"; self.ran=0
    @property
    def priority(self): return int(self._pri.classical)
class Process:
    def __init__(self, pid, name, task_id): self.pid=pid; self.name=name; self.task_id=task_id; self.state="alive"
class Kernel:
    def __init__(self):
        self.ports={}; self._port=1; self.tasks={}; self.threads={}; self._tid=1; self.processes={}; self._pid=100; self.current_pid=None
        self.files={}; self.dirs={"/"}; self._tick=WaveScalar(0); self._sent=WaveScalar(0); self._recv=WaveScalar(0); self.page_size=PAGE_SIZE
        self._clock=FieldClock(); self._store=ResidentInstanceStore()
    @property
    def tick_count(self): return int(self._tick.classical)
    @property
    def msg_sent(self): return int(self._sent.classical)
    @property
    def msg_received(self): return int(self._recv.classical)
    def create_port(self):
        p=Port(self._port); self.ports[p.name]=p; self._port+=1; self._store.register(str(p.name), p); return p.name
    def port_rights(self, name): return dict(self.ports[name].rights)
    def make_send_right(self, name): self.ports[name].rights["send"]+=1; return self.ports[name].rights["send"]
    def make_send_once_right(self, name): self.ports[name].rights["send_once"]+=1; return self.ports[name].rights["send_once"]
    def destroy_port(self, name):
        p=self.ports.pop(name); p.dead=True; p.queue=FieldStampQueue(clock=FIELD_CLOCK_FINE); return 0
    def port_queue_len(self, name): return len(self.ports[name].queue)
    def send_msg(self, dest, data, label=0, sender=None, send_once=False):
        p=self.ports[dest]
        if send_once:
            if p.rights["send_once"]<1: raise ValueError("no send-once right")
            p.rights["send_once"]-=1
        elif p.rights["send"]<1: raise ValueError("no send right")
        if isinstance(data,str): data=data.encode()
        p.queue.put(Message(data,label,sender)); self._sent=WaveScalar(self.msg_sent+1); return 0
    def receive_msg(self, name):
        p=self.ports[name]
        if len(p.queue)==0: return None
        self._recv=WaveScalar(self.msg_received+1); return p.queue.get()
    def create_task(self, name):
        t=Task(self._tid, name); self._tid+=1; self.tasks[t.tid]=t; self._store.register(str(t.tid), t); return t
    def create_thread(self, task_id, name, priority=31):
        th=Thread(self._tid, task_id, name, priority); self._tid+=1; self.threads[th.tid]=th; self._store.register(str(th.tid), th); return th
    def schedule(self):
        ready=[t for t in self.threads.values() if t.state=="ready"]
        if not ready: return None
        ready.sort(key=lambda t:(-t.priority, t.tid)); t=ready[0]; t.ran+=1; self._tick=WaveScalar(self.tick_count+1); return t.tid
    def exit_thread(self, tid): self.threads[tid].state="dead"; return 0
    def task_threads(self, task_id): return sorted(t.tid for t in self.threads.values() if t.task_id==task_id)
    def terminate_task(self, task_id):
        self.tasks[task_id].state="dead"
        for t in self.threads.values():
            if t.task_id==task_id: t.state="dead"
        return 0
    def vm_allocate(self, task_id, size):
        task=self.tasks[task_id]; n=max(1,(size+PAGE_SIZE-1)//PAGE_SIZE); addr=4096
        while any(addr < e[0]+e[1] and e[0] < addr+n*PAGE_SIZE for e in task.entries): addr+=PAGE_SIZE
        task.entries.append((addr, n*PAGE_SIZE)); task.entries.sort()
        for i in range(n): task.pages[addr+i*PAGE_SIZE]=ResidentArray([0.0]*PAGE_SIZE)
        return addr
    def vm_deallocate(self, task_id, addr):
        task=self.tasks[task_id]; ent=[e for e in task.entries if e[0]==addr]
        if not ent: raise ValueError("no such map entry")
        task.entries.remove(ent[0])
        for a in [a for a in task.pages if addr <= a < addr+ent[0][1]]: del task.pages[a]
        return 0
    def vm_map_entries(self, task_id): return sorted(self.tasks[task_id].entries)
    def vm_resident_pages(self, task_id): return len(self.tasks[task_id].pages)
    def vm_write(self, task_id, addr, data):
        if isinstance(data,str): data=data.encode()
        task=self.tasks[task_id]; vals={}
        for pg,arr in task.pages.items(): vals[pg]=bytearray(_bytes(arr))
        for off,b in enumerate(data):
            pg=addr+off-((addr+off)%PAGE_SIZE); po=(addr+off)%PAGE_SIZE
            if pg not in vals: raise ValueError("address not mapped")
            vals[pg][po]=b
        for pg,buf in vals.items(): task.pages[pg]=_arr(buf)
        return len(data)
    def vm_read(self, task_id, addr, n=-1):
        task=self.tasks[task_id]
        if n<0:
            ent=[e for e in task.entries if e[0]<=addr<e[0]+e[1]]
            if not ent: raise ValueError("address not mapped")
            n=ent[0][0]+ent[0][1]-addr
        out=bytearray()
        for off in range(n):
            pg=addr+off-((addr+off)%PAGE_SIZE); po=(addr+off)%PAGE_SIZE
            out.append(int(task.pages[pg].to_list()[po])&0xFF)
        return bytes(out)
    def create_process(self, name):
        task=self.create_task(name); th=self.create_thread(task.tid, name+"-main", 31)
        p=Process(self._pid, name, task.tid); self._pid+=1; self.processes[p.pid]=p; self.current_pid=p.pid; self._store.register(str(p.pid), p); return p
    def get_process(self, pid): return self.processes.get(pid)
    def process_list(self): return sorted(pid for pid,p in self.processes.items() if p.state=="alive")
    def exit_process(self, pid):
        p=self.processes[pid]; p.state="dead"; self.terminate_task(p.task_id)
        if self.current_pid==pid: self.current_pid=None
        return 0
    def syscall(self, name, *args):
        if name=="getpid":
            if self.current_pid is None: raise ValueError("no current process")
            return self.current_pid
        if name=="open":
            if args[0] not in self.files: self.files[args[0]]=_arr(b"")
            return args[0]
        if name=="write":
            buf=bytearray(_bytes(self.files[args[0]])) if args[0] in self.files else bytearray(); data=args[1].encode() if isinstance(args[1],str) else args[1]
            off=args[2] if len(args)>2 else 0
            if off>len(buf): buf.extend(b"\x00"*(off-len(buf)))
            end=off+len(data)
            if end>len(buf): buf.extend(b"\x00"*(end-len(buf)))
            buf[off:end]=data; self.files[args[0]]=_arr(buf); return len(data)
        if name=="read":
            b=_bytes(self.files[args[0]]); off=args[1] if len(args)>1 else 0; n=args[2] if len(args)>2 else -1
            return b[off:] if n<0 else b[off:off+n]
        if name=="mkdir": self.dirs.add(args[0]); return 0
        if name=="unlink": del self.files[args[0]]; return 0
        if name=="fork":
            parent=self.processes[self.current_pid]; child=self.create_process(parent.name+"-child"); return child.pid
        if name=="exit": return self.exit_process(args[0] if args else self.current_pid)
        if name=="kill": return self.exit_process(args[0])
        raise ValueError(f"unknown syscall {name}")
def new_kernel(): return Kernel()
