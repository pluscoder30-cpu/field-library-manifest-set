"""system-call-interface — field-native form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech is a self-funded lab. Windows and Linux, one codebase.

Roads: call table -> SIL-07 ResidentArray (resident arrays), re-synced on every registration and read back on every lookup; dispatch ordering -> SIL-04 field stamps (FieldStampQueue/FieldClock), the queue drained on every dispatch and the stamps compared through the clock road's elapsed; fd lifetime -> SIL-02 ResidentInstanceStore, consulted on every fd read, with the fd table itself held as SIL-07 resident rows read back on every fd judgement; boundary -> SIL-09 GuestContract (host kernel is the guest on the far side, named as the boundary, never claimed converted); scalars -> SIL-12 WaveScalar, entered on the way in and read back on the way out. No host syscall is issued by this form.
"""
import sys as _sys
from pathlib import Path as _P
_r=_P(__file__).resolve().parents[5]/"board-000"/"roads"
if str(_r) not in _sys.path: _sys.path.insert(0,str(_r))
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldStampQueue
from sil01_host_clock import FieldClock, elapsed as _clock_elapsed
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar
BOUNDARY = split_dependencies(["system-call-interface"], endpoints=[GuestContract("host-kernel","guest contract")])
HOST_KERNEL_CONTRACT = BOUNDARY.guest_contracts[0]

# errno surface (documented, returned negated)
EPERM=1; ENOENT=2; EINTR=4; EBADF=9; EFAULT=14; EEXIST=17; EINVAL=22; ENOSYS=38; EMFILE=24
O_RDONLY=0; O_WRONLY=1; O_RDWR=2; O_CREAT=64; O_TRUNC=512; O_APPEND=1024
SEEK_SET=0; SEEK_CUR=1; SEEK_END=2
SIG_BLOCK=0; SIG_UNBLOCK=1; SIG_SETMASK=2
SIGHUP=1; SIGINT=2; SIGKILL=9; SIGTERM=15; SIGUSR1=10; SIGUSR2=12
SYS_read=0; SYS_write=1; SYS_open=2; SYS_close=3; SYS_lseek=8; SYS_pipe=22; SYS_dup=32; SYS_getpid=39; SYS_kill=62; SYS_sigaction=13; SYS_sigprocmask=14
CALL_NAMES={0:"read",1:"write",2:"open",3:"close",8:"lseek",13:"rt_sigaction",14:"rt_sigprocmask",22:"pipe",32:"dup",39:"getpid",62:"kill"}
class Fault(Exception): pass
class UserMemory:
    """Simulated user address space: copy-in/copy-out surface, with fault regions."""
    def __init__(self):
        self._data={}; self._fault=set(); self._next=4096
    def alloc(self, data=b""):
        addr=self._next; self._next+=4096
        self._data[addr]=bytearray(data); return addr
    def protect(self, addr): self._fault.add(addr)
    def unprotect(self, addr): self._fault.discard(addr)
    def write_raw(self, addr, data): self._data[addr]=bytearray(data)
    def read_raw(self, addr): return bytes(self._data.get(addr, b""))
    def copy_in(self, addr, count):
        if addr in self._fault or addr not in self._data: raise Fault("EFAULT")
        return bytes(self._data[addr][:count])
    def copy_out(self, addr, data):
        if addr in self._fault or addr not in self._data: raise Fault("EFAULT")
        self._data[addr]=bytearray(data); return len(data)
class _File:
    def __init__(self, path, data, writable):
        self.path=path; self.data=data; self.pos=0; self.writable=writable; self.readable=True; self.kind="file"
class _PipeEnd:
    def __init__(self, buf, writable): self.buf=buf; self.writable=writable; self.kind="pipe"; self.path=None
class _Console:
    def __init__(self, name, writable): self.name=name; self.writable=writable; self.kind="console"; self.buf=bytearray()

# One fd in the resident fd table, three resident values wide:
# fd number, kind code (1 = file, 2 = pipe, 3 = console),
# writable code (1 = writable, 2 = not writable).
_FD_ROW=3
_KIND_CODE={"file":1.0,"pipe":2.0,"console":3.0}
_KIND_NAME={1.0:"file",2.0:"pipe",3.0:"console"}
_WRITABLE=1.0; _NOT_WRITABLE=2.0

class Kernel:
    """Documented system-call interface, field form: the call table,
    dispatch, fd table and signal masks run on the resident forms
    named in the module docstring; handler callables, fd entry
    objects, file bytes and user memory are guest carriage, read at
    the boundary and never judged from."""
    def __init__(self, pid=4242):
        self._pid_wave=WaveScalar(pid); self.pid=int(self._pid_wave.classical)
        self.fs={}; self.memory=UserMemory()
        self._clock=FieldClock(); self._store=ResidentInstanceStore(); self._dispatch_q=FieldStampQueue(clock=self._clock)
        self._dispatch_stamps=[]; self._log=[]
        # Guest carriage: handler callables indexed by call number.
        # No judgement is made from this carriage — existence of a
        # call number is read from the resident call table below.
        self._handlers={}
        for nr in CALL_NAMES: self._handlers[nr]=getattr(self,"_sys_"+CALL_NAMES[nr]) if hasattr(self,"_sys_"+CALL_NAMES[nr]) else None
        # explicit binding (rt_ names)
        self._handlers[13]=self._sys_sigaction; self._handlers[14]=self._sys_sigprocmask
        self._table_arr=ResidentArray([]); self._sync_table()
        # fd table: resident rows judge; entry objects are guest
        # carriage indexed by the fd the resident form produces.
        self._fd_arr=ResidentArray([]); self._fds={}
        self._install_fd(_Console("stdin",False)); self._install_fd(_Console("stdout",True)); self._install_fd(_Console("stderr",True))
        # signal masks: resident arrays of signal numbers, read back
        # on every judgement; handler callables are guest carriage.
        self._pending_arr=ResidentArray([]); self._blocked_arr=ResidentArray([]); self._actions={}
    # -- scalars (SIL-12) ------------------------------------------------
    def _wave_int(self, v): return int(WaveScalar(int(v)).classical)
    def _ret(self, ret):
        if isinstance(ret,int) and not isinstance(ret,bool): return int(WaveScalar(ret).classical)
        return ret
    # -- call table (SIL-07 resident array) ------------------------------
    def _sync_table(self):
        self._table_arr=ResidentArray([float(n) for n in sorted(self._handlers)])
    def _table_numbers(self): return [int(v) for v in self._table_arr.to_list()]
    def register_handler(self, nr, fn):
        self._handlers[self._wave_int(nr)]=fn; self._sync_table(); return 0
    def lookup(self, nr):
        nr=self._wave_int(nr)
        if nr not in self._table_numbers(): return None
        return self._handlers.get(nr)
    def call_table(self): return [(nr, CALL_NAMES.get(nr,"custom")) for nr in self._table_numbers()]
    # -- fd table (SIL-07 resident rows, SIL-02 resident store) ----------
    def _fd_rows(self):
        flat=self._fd_arr.to_list()
        return [tuple(flat[i:i+_FD_ROW]) for i in range(0,len(flat),_FD_ROW)]
    def _sync_fds(self, rows):
        rows=sorted(rows); self._fd_arr=ResidentArray([float(v) for row in rows for v in row])
    def _fd_row(self, fd):
        fd=float(self._wave_int(fd))
        for row in self._fd_rows():
            if row[0]==fd: return row
        return None
    def _install_fd(self, entry):
        rows=self._fd_rows(); used={int(r[0]) for r in rows}
        fd=0
        while fd in used: fd+=1
        fd=self._wave_int(fd)
        rows.append((float(fd), _KIND_CODE[entry.kind], _WRITABLE if entry.writable else _NOT_WRITABLE))
        self._sync_fds(rows); self._fds[fd]=entry; self._store.register(f'fd{fd}', entry); return fd
    def _alloc_fd(self, entry): return self._install_fd(entry)
    def _fd_entry(self, fd):
        row=self._fd_row(fd)
        if row is None: return None, None
        entry=self._fds.get(int(row[0]))
        if entry is None: return None, None
        if self._store.get(f'fd{int(row[0])}', entry) is not entry: return None, None
        return row, entry
    def fd_table(self):
        out={}
        for row in self._fd_rows():
            e=self._fds.get(int(row[0]))
            out[int(row[0])]=(_KIND_NAME[row[1]], getattr(e,"path",None) or getattr(e,"name",None))
        return out
    def stdout_data(self):
        row, e=self._fd_entry(1); return bytes(e.buf)
    # -- dispatch (SIL-04 field-stamp order) -----------------------------
    def dispatch_log(self): return list(self._log)
    def dispatch_stamps(self): return list(self._dispatch_stamps)
    def syscall(self, nr, *args):
        nr=self._wave_int(nr)
        fn=self.lookup(nr)
        if fn is None: self._log.append((nr,args,-ENOSYS)); return -ENOSYS
        stamp=self._dispatch_q.put((nr,args))
        if self._dispatch_stamps:
            # The ordering judgement compares two FieldClock readings
            # through the clock road's own elapsed: the previous
            # dispatch stamp against this one.
            assert _clock_elapsed(self._dispatch_stamps[-1], stamp) > 0
        self._dispatch_stamps.append(stamp)
        dnr, dargs=self._dispatch_q.get()
        try: ret=fn(*dargs)
        except Fault: ret=-EFAULT
        except Exception: ret=-EINVAL
        ret=self._ret(ret); self._log.append((dnr,dargs,ret)); return ret
    # handlers / typed helpers (same surface)
    def _sys_open(self, path, flags=0, mode=0o644):
        if path not in self.fs:
            if not (flags & O_CREAT): return -ENOENT
            self.fs[path]=bytearray()
        if (flags & O_CREAT) and False: return -EEXIST
        data=self.fs[path]
        if flags & O_TRUNC: del data[:]
        e=_File(path,data, writable=(flags&3)!=O_RDONLY)
        if flags & O_APPEND: e.pos=len(data)
        return self._alloc_fd(e)
    def sys_open(self, path, flags=0, mode=0o644): return self.syscall(SYS_open, path, flags, mode)
    def _sys_write(self, fd, data):
        row, e=self._fd_entry(fd)
        if e is None: return -EBADF
        if row[2]!=_WRITABLE: return -EBADF
        if isinstance(e,_Console):
            e.buf+=bytes(data); return len(data)
        if isinstance(e,_PipeEnd):
            e.buf+=bytes(data); return len(data)
        d=e.data; end=e.pos+len(data)
        if end>len(d): d.extend(b"\x00"*(end-len(d)))
        d[e.pos:end]=data; e.pos=end; return len(data)
    def sys_write(self, fd, data): return self.syscall(SYS_write, fd, bytes(data))
    def _sys_read(self, fd, count):
        row, e=self._fd_entry(fd)
        if e is None: return -EBADF
        if isinstance(e,_Console): return b""
        if isinstance(e,_PipeEnd):
            out=bytes(e.buf[:count]); del e.buf[:len(out)]; return out
        out=bytes(e.data[e.pos:e.pos+count]); e.pos+=len(out); return out
    def sys_read(self, fd, count): return self.syscall(SYS_read, fd, int(count))
    def _sys_close(self, fd):
        row, e=self._fd_entry(fd)
        if e is None: return -EBADF
        rows=[r for r in self._fd_rows() if r[0]!=row[0]]; self._sync_fds(rows)
        del self._fds[int(row[0])]; return 0
    def sys_close(self, fd): return self.syscall(SYS_close, fd)
    def _sys_lseek(self, fd, off, whence):
        row, e=self._fd_entry(fd)
        if e is None or row[1]!=_KIND_CODE["file"]: return -EBADF if e is None else -EINVAL
        base={0:0,1:e.pos,2:len(e.data)}.get(whence)
        if base is None: return -EINVAL
        e.pos=int(WaveScalar(max(0,base+int(WaveScalar(int(off)).classical))).classical); return e.pos
    def sys_lseek(self, fd, off, whence): return self.syscall(SYS_lseek, fd, off, whence)
    def _sys_pipe(self):
        buf=bytearray(); r=self._alloc_fd(_PipeEnd(buf,False)); w=self._alloc_fd(_PipeEnd(buf,True)); return (r,w)
    def sys_pipe(self): return self.syscall(SYS_pipe)
    def _sys_dup(self, fd):
        row, e=self._fd_entry(fd)
        if e is None: return -EBADF
        return self._alloc_fd(e)
    def sys_dup(self, fd): return self.syscall(SYS_dup, fd)
    def _sys_getpid(self): return int(self._pid_wave.classical)
    def sys_getpid(self): return self.syscall(SYS_getpid)
    def _sys_sigaction(self, sig, handler):
        old=self._actions.get(sig); self._actions[sig]=handler; return old
    def sys_sigaction(self, sig, handler): return self.syscall(SYS_sigaction, sig, handler)
    # -- signal masks (resident arrays) ----------------------------------
    def _sig_numbers(self, arr): return [int(v) for v in arr.to_list()]
    def _sig_sync(self, which, numbers):
        arr=ResidentArray([float(n) for n in sorted(set(numbers))])
        if which=="pending": self._pending_arr=arr
        else: self._blocked_arr=arr
    def _sys_sigprocmask(self, how, sigs):
        old=set(self._sig_numbers(self._blocked_arr))
        s={self._wave_int(x) for x in (sigs or [])}
        cur=set(old)
        if how==SIG_BLOCK: cur|=s
        elif how==SIG_UNBLOCK: cur-=s
        elif how==SIG_SETMASK: cur=s
        else: return -EINVAL
        self._sig_sync("blocked", cur)
        return old
    def sys_sigprocmask(self, how, sigs): return self.syscall(SYS_sigprocmask, how, sigs)
    def _sys_kill(self, pid, sig):
        if WaveScalar(int(pid))!=self._pid_wave: return -EPERM
        return self.send_signal(sig)
    def sys_kill(self, pid, sig): return self.syscall(SYS_kill, pid, sig)
    # boundary copy surface
    def copy_in(self, addr, count):
        try: return self.memory.copy_in(addr, count)
        except Fault: return -EFAULT
    def copy_out(self, addr, data):
        try: return self.memory.copy_out(addr, bytes(data))
        except Fault: return -EFAULT
    # signals
    def send_signal(self, sig):
        cur=self._sig_numbers(self._pending_arr); cur.append(self._wave_int(sig))
        self._sig_sync("pending", cur); return 0
    def pending_signals(self): return self._sig_numbers(self._pending_arr)
    def blocked_mask(self): return self._sig_numbers(self._blocked_arr)
    def deliver_signals(self):
        delivered=[]; blocked=set(self.blocked_mask())
        for sig in self.pending_signals():
            if sig in blocked and sig!=SIGKILL: continue
            delivered.append(sig)
            cur=self._sig_numbers(self._pending_arr); cur.remove(sig); self._sig_sync("pending", cur)
            h=self._actions.get(sig)
            if callable(h): h(sig)
        return delivered

# Field-form identity helpers (same observable values as reference)
def boundary_description(): return HOST_KERNEL_CONTRACT.describe()
def call_table_array(k): return k._table_arr.to_list()
