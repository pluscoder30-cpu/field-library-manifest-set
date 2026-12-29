
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""gVisor userspace kernel core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

The conversion is the kernel's service surface in field form, not a
Go port — named exactly so. Roads applied (intake scan, P-001 entry
11): SIL-09 network I/O (850 sample hits) — the netstack's socket
surface converts at the guest-contract boundary; SIL-04 thread/lock
(83) — futex wake order is carried by field stamps, read back from
the FieldStampQueue; SIL-02 cache/expiry (83) — Sentry instances stand resident in the
resident instance store; SIL-08 compiled bodies (55 signature hits;
no compiled body found on disk at intake) — the Sentry's Go bodies
stand named, the service surface here is the field form of their
documented behaviour; SIL-12 scalar values (72) — file offsets and
futex values are WaveScalars; SIL-07 value arrays (57) — file and
socket buffers are ResidentArrays in the holographic store, read
back through to_list() on every read and write.

The Gofer boundary is named at full strength: host-file records cross
only through the Gofer; the Sentry never reaches past it.
"""
import errno as _errno
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldStampQueue
from sil05_rng_seed import PhiWalkRNG
from sil07_value_arrays import ResidentArray
from sil08_compiled_bodies import name_compiled_body
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar

SYS_READ=0; SYS_WRITE=1; SYS_OPEN=2; SYS_CLOSE=3; SYS_FUTEX=202
SYS_SOCKET=41; SYS_CONNECT=42; SYS_ACCEPT=43; SYS_SENDTO=44; SYS_RECVFROM=45; SYS_BIND=49; SYS_LISTEN=50
FUTEX_WAIT=0; FUTEX_WAKE=1
ENOENT=_errno.ENOENT; EBADF=_errno.EBADF; EAGAIN=_errno.EAGAIN; EINVAL=_errno.EINVAL
GUEST_ENDPOINTS = split_dependencies(
    ["gvisor-netstack"], endpoints=[GuestContract("netstack-socket", "guest contract")])
# SIL-08: the Sentry's compiled Go bodies, named at their label.
SENTRY_BODIES = [name_compiled_body("gvisor", "pkg/sentry", source_in_tree=False)]

class SyscallError(Exception):
    def __init__(self, err): super().__init__(err); self.errno=err

class Gofer:
    """The Gofer boundary, at full strength: host-file records cross
    only through here, each crossing stamped on the field clock."""
    def __init__(self, host_files=None):
        self._host=dict(host_files or {}); self.calls=[]
        self._clock=FieldClock()
    def fetch(self, path):
        self.calls.append(("fetch", path, self._clock.now()))
        if path not in self._host: raise SyscallError(ENOENT)
        return self._host[path]
    def store(self, path, data):
        self.calls.append(("store", path, self._clock.now())); self._host[path]=bytes(data)
    def host_files(self): return dict(self._host)

class _File:
    def __init__(self, path, data, writable):
        self.path=path; self._data=ResidentArray([float(b) for b in data], dtype="uint8")
        self._pos=WaveScalar(0); self.writable=writable; self.is_socket=False
    @property
    def pos(self): return int(self._pos.classical)
    @pos.setter
    def pos(self, v): self._pos=WaveScalar(int(v))
class _SocketFile:
    def __init__(self):
        self.is_socket=True; self._buf=ResidentArray([], dtype="uint8")
        self.peer=None; self.closed=False; self.listener=None; self.endpoint=None
    def _append(self, data):
        cur=[int(v) for v in self._buf.to_list()]
        cur.extend(int(b) for b in data)
        self._buf=ResidentArray([float(b) for b in cur], dtype="uint8")
    def _take(self, n):
        cur=self._buf.to_list()
        chunk=bytes(int(v) for v in cur[:n])
        self._buf=ResidentArray([float(v) for v in cur[len(chunk):]], dtype="uint8")
        return chunk

class Sentry:
    """The Sentry's syscall surface at its label, in field form."""
    _store = ResidentInstanceStore()   # SIL-02: instances resident
    def __init__(self, gofer=None):
        self._gofer=gofer or Gofer()
        self._fds={}; self._next_fd=3; self._futex={}; self._listeners={}
        self.syscall_log=[]
        self._clock=FieldClock(); self._rng=PhiWalkRNG("gvisor-sentry")
        self.identity=self._rng.random()
        self._order=FieldStampQueue(clock=FIELD_CLOCK_FINE)
        self._wake_order=[]
        Sentry._store.register("sentry", self)
    def wake_order(self): return list(self._wake_order)
    def _alloc(self, f):
        fd=self._next_fd; self._next_fd+=1; self._fds[fd]=f; return fd
    def _get(self, fd):
        if fd not in self._fds: raise SyscallError(EBADF)
        return self._fds[fd]
    def sys_open(self, path, flags="r"):
        data=self._gofer.fetch(path)
        return self._alloc(_File(path, data, writable=("w" in flags or "a" in flags)))
    def sys_close(self, fd):
        self._get(fd); del self._fds[fd]; return 0
    def sys_read(self, fd, n):
        f=self._get(fd)
        if getattr(f,"is_socket",False):
            if len(f._buf):
                return f._take(n)
            if f.closed: return b""
            raise SyscallError(EAGAIN)
        cur=f._data.to_list()
        chunk=bytes(int(v) for v in cur[f.pos:f.pos+n]); f.pos=f.pos+len(chunk); return chunk
    def sys_write(self, fd, data):
        f=self._get(fd); data=bytes(data)
        if getattr(f,"is_socket",False):
            if f.peer is None: raise SyscallError(EINVAL)
            f.peer._append(data); return len(data)
        if not f.writable: raise SyscallError(EBADF)
        cur=[int(v) for v in f._data.to_list()]
        end=f.pos+len(data)
        if end>len(cur): cur.extend([0]*(end-len(cur)))
        cur[f.pos:end]=[int(b) for b in data]; f.pos=end
        f._data=ResidentArray([float(b) for b in cur], dtype="uint8")
        self._gofer.store(f.path, bytes(cur)); return len(data)
    def sys_futex(self, addr, op, val):
        # SIL-04/SIL-12: futex values are WaveScalars, wake order by field stamp.
        if op==FUTEX_WAIT:
            cur=self._futex.get(addr, WaveScalar(0)).classical
            if int(cur)!=val: raise SyscallError(EAGAIN)
            return 0
        if op==FUTEX_WAKE:
            self._order.put(addr)
            woken=self._order.get()
            self._wake_order.append(woken)
            self._futex[addr]=WaveScalar(self.futex_value(addr)+1)
            return min(int(val),1) if val else 0
        raise SyscallError(EINVAL)
    def futex_set(self, addr, val): self._futex[addr]=WaveScalar(int(val))
    def futex_value(self, addr):
        v=self._futex.get(addr); return int(v.classical) if v is not None else 0
    def sys_socket(self): return self._alloc(_SocketFile())
    def sys_bind(self, fd, endpoint):
        f=self._get(fd); f.endpoint=endpoint; return 0
    def sys_listen(self, fd, backlog=5):
        f=self._get(fd); self._listeners[f.endpoint]=[]; f.listener=f.endpoint; return 0
    def sys_connect(self, fd, endpoint):
        f=self._get(fd)
        if endpoint not in self._listeners: raise SyscallError(_errno.ECONNREFUSED)
        peer=_SocketFile(); f.peer=peer; peer.peer=f; f.endpoint=endpoint
        self._listeners[endpoint].append(peer); return 0
    def sys_accept(self, fd):
        f=self._get(fd); q=self._listeners.get(f.listener,[])
        if not q: raise SyscallError(EAGAIN)
        return self._alloc(q.pop(0))
    def dispatch(self, nr, *args):
        table={SYS_READ:self.sys_read, SYS_WRITE:self.sys_write, SYS_OPEN:self.sys_open,
               SYS_CLOSE:self.sys_close, SYS_FUTEX:self.sys_futex, SYS_SOCKET:self.sys_socket,
               SYS_BIND:self.sys_bind, SYS_LISTEN:self.sys_listen, SYS_CONNECT:self.sys_connect,
               SYS_ACCEPT:self.sys_accept}
        if nr not in table: raise SyscallError(_errno.ENOSYS)
        self.syscall_log.append(nr); return table[nr](*args)
    def gofer(self): return self._gofer
