
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""strace documented tracing surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Boundary, at full strength: the ptrace machinery itself is the host's and is named as the boundary, not converted. The converted surface is strace 6.12's documented tracing surface only — the trace event stream (attach / enter / exit), argument decoding for the common classes (fd, path, memory, signals), the -e trace= filter / qualifier surface, output formatting of traced calls, and the -c statistics surface.

Roads applied (intake scan P-002 §9, strace: SIL-01 31 hits, SIL-02 193, SIL-03 3, SIL-05 25, SIL-06 24, SIL-07 96, SIL-09 97, SIL-10 5, SIL-11 4, SIL-12 97 in the sample): trace event buffers are ResidentArrays in the holographic store (SIL-07); event ordering is carried by field stamps (SIL-04 FieldStampQueue / FieldLock); timestamps are field-clock stamps (SIL-01 FieldClock) judged on the judged-by side with the guest stamp carried alongside (SIL-06 JudgedTimestamp); counters — sequence, call counts, error counts — are WaveScalars (SIL-12); the fd table stands resident (SIL-02 FieldCache); I/O stands at the split (SIL-09): this module's own formatting logic converts, the ptrace endpoint and the output stream stand as guest contracts, never claimed converted.
"""
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FieldCache
from sil04_thread_lock import FieldStampQueue
from sil06_fs_timestamps import JudgedTimestamp, classify_timestamp
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar

PTRACE_BOUNDARY = ("the ptrace machinery itself is the host's; the converted "
                   "surface is strace's documented tracing surface only")
TIMESTAMP_KIND = classify_timestamp(is_files_own_record=False)
GUEST_ENDPOINTS = split_dependencies(
    ["stracefield-output"],
    endpoints=[GuestContract("host-ptrace", "guest contract"),
               GuestContract("host-output-stream", "guest contract")])

SIGNAL_NAMES = {1: "SIGHUP", 2: "SIGINT", 3: "SIGQUIT", 6: "SIGABRT",
                9: "SIGKILL", 11: "SIGSEGV", 13: "SIGPIPE", 14: "SIGALRM",
                15: "SIGTERM", 17: "SIGCHLD", 19: "SIGSTOP"}
ERRNO_NAMES = {1: ("EPERM", "Operation not permitted"),
               2: ("ENOENT", "No such file or directory"),
               9: ("EBADF", "Bad file descriptor"),
               11: ("EAGAIN", "Resource temporarily unavailable"),
               13: ("EACCES", "Permission denied"),
               14: ("EFAULT", "Bad address"),
               22: ("EINVAL", "Invalid argument")}

# name -> (class, [(arg name, arg type), ...])
SYSCALLS = {
    "read": ("desc", [("fd", "fd"), ("buf", "buf"), ("count", "int")]),
    "write": ("desc", [("fd", "fd"), ("buf", "buf"), ("count", "int")]),
    "close": ("desc", [("fd", "fd")]),
    "lseek": ("desc", [("fd", "fd"), ("offset", "int"), ("whence", "int")]),
    "ioctl": ("desc", [("fd", "fd"), ("request", "int"), ("arg", "addr")]),
    "dup": ("desc", [("oldfd", "fd")]),
    "dup3": ("desc", [("oldfd", "fd"), ("newfd", "fd"), ("flags", "int")]),
    "pipe2": ("desc", [("pipefd", "addr"), ("flags", "int")]),
    "openat": ("file", [("dirfd", "dirfd"), ("pathname", "path"),
                        ("flags", "open_flags"), ("mode", "int")]),
    "open": ("file", [("pathname", "path"), ("flags", "open_flags"),
                      ("mode", "int")]),
    "newfstatat": ("file", [("dirfd", "dirfd"), ("pathname", "path"),
                            ("statbuf", "addr"), ("flags", "int")]),
    "stat": ("file", [("pathname", "path"), ("statbuf", "addr")]),
    "mmap": ("memory", [("addr", "addr"), ("length", "int"),
                        ("prot", "prot_flags"), ("flags", "int"),
                        ("fd", "fd"), ("offset", "int")]),
    "munmap": ("memory", [("addr", "addr"), ("length", "int")]),
    "mprotect": ("memory", [("addr", "addr"), ("length", "int"),
                            ("prot", "prot_flags")]),
    "brk": ("memory", [("addr", "addr")]),
    "socket": ("network", [("domain", "int"), ("type", "int"),
                           ("protocol", "int")]),
    "connect": ("network", [("fd", "fd"), ("addr", "addr"),
                            ("addrlen", "int")]),
    "bind": ("network", [("fd", "fd"), ("addr", "addr"),
                         ("addrlen", "int")]),
    "listen": ("network", [("fd", "fd"), ("backlog", "int")]),
    "accept": ("network", [("fd", "fd"), ("addr", "addr"),
                           ("addrlen", "addr")]),
    "sendto": ("network", [("fd", "fd"), ("buf", "buf"), ("length", "int"),
                           ("flags", "int"), ("addr", "addr"),
                           ("addrlen", "int")]),
    "recvfrom": ("network", [("fd", "fd"), ("buf", "buf"), ("length", "int"),
                             ("flags", "int"), ("addr", "addr"),
                             ("addrlen", "addr")]),
    "kill": ("signal", [("pid", "int"), ("sig", "signal")]),
    "tgkill": ("signal", [("tgid", "int"), ("tid", "int"),
                          ("sig", "signal")]),
    "rt_sigaction": ("signal", [("sig", "signal"), ("act", "addr"),
                                ("oact", "addr"), ("sigsetsize", "int")]),
    "rt_sigprocmask": ("signal", [("how", "int"), ("set", "addr"),
                                  ("oset", "addr"), ("sigsetsize", "int")]),
    "clone": ("process", [("flags", "int"), ("stack", "addr"),
                          ("tls", "addr")]),
    "execve": ("process", [("filename", "path"), ("argv", "addr"),
                           ("envp", "addr")]),
    "fork": ("process", []),
    "vfork": ("process", []),
    "wait4": ("process", [("pid", "int"), ("status", "addr"),
                          ("options", "int"), ("rusage", "addr")]),
    "exit": ("process", [("status", "int")]),
    "exit_group": ("process", [("status", "int")]),
    "getpid": ("process", []),
    "nanosleep": ("process", [("duration", "addr"), ("rem", "addr")]),
    "futex": ("ipc", [("uaddr", "addr"), ("op", "int"), ("val", "int"),
                      ("timeout", "addr")]),
    "shmget": ("ipc", [("key", "int"), ("size", "int"), ("flags", "int")]),
    "shmat": ("ipc", [("shmid", "int"), ("addr", "addr"),
                      ("flags", "int")]),
    "msgget": ("ipc", [("key", "int"), ("flags", "int")]),
    "semget": ("ipc", [("key", "int"), ("nsems", "int"),
                       ("flags", "int")]),
}

TRACE_CLASSES = {}
for _name, (_klass, _spec) in SYSCALLS.items():
    TRACE_CLASSES.setdefault(_klass, []).append(_name)
for _klass in TRACE_CLASSES:
    TRACE_CLASSES[_klass] = sorted(TRACE_CLASSES[_klass])
CLASS_NAMES = sorted(TRACE_CLASSES)


def syscall_class(name):
    entry = SYSCALLS.get(name)
    return entry[0] if entry else None


def _quote(text):
    return '"' + str(text).replace("\\", "\\\\").replace('"', '\\"') + '"'


def decode_fd(value, fd_table=None):
    if fd_table and value in fd_table:
        return f"{value}<{fd_table[value]}>"
    return str(value)


def decode_path(value):
    return _quote(value)


def decode_memory(value):
    if value is None or value == 0:
        return "NULL"
    if isinstance(value, (bytes, bytearray)):
        data = bytes(value)
        try:
            text = data.decode("utf-8")
            if all(ch.isprintable() or ch in "\n\t" for ch in text):
                return _quote(text)
        except UnicodeDecodeError:
            pass
        return "0x" + data.hex()
    return hex(value)


def decode_signal(value):
    if isinstance(value, str):
        return value
    return SIGNAL_NAMES.get(value, f"SIG{value}")


_OPEN_ACCESS = {0: "O_RDONLY", 1: "O_WRONLY", 2: "O_RDWR"}
_OPEN_BITS = [(0o2000000, "O_CLOEXEC"), (0o2000, "O_APPEND"),
              (0o1000, "O_TRUNC"), (0o100, "O_CREAT"),
              (0o4000, "O_NONBLOCK")]


def decode_open_flags(value):
    parts = [_OPEN_ACCESS.get(value & 0o3, str(value & 0o3))]
    for bit, name in _OPEN_BITS:
        if value & bit:
            parts.append(name)
    return "|".join(parts)


_PROT_BITS = [(1, "PROT_READ"), (2, "PROT_WRITE"), (4, "PROT_EXEC")]


def decode_prot_flags(value):
    if value == 0:
        return "PROT_NONE"
    return "|".join(name for bit, name in _PROT_BITS if value & bit)


def decode_arg(arg_type, value, fd_table=None):
    if arg_type == "fd":
        return decode_fd(value, fd_table)
    if arg_type == "dirfd":
        return "AT_FDCWD" if value == -100 else decode_fd(value, fd_table)
    if arg_type == "path":
        return decode_path(value)
    if arg_type in ("buf", "addr"):
        return decode_memory(value)
    if arg_type == "signal":
        return decode_signal(value)
    if arg_type == "open_flags":
        return decode_open_flags(value)
    if arg_type == "prot_flags":
        return decode_prot_flags(value)
    return str(value)


def _decode_generic(value, fd_table=None):
    if value is None:
        return "NULL"
    if isinstance(value, (bytes, bytearray, str)):
        return decode_memory(value) if isinstance(value, (bytes, bytearray)) else _quote(value)
    return str(value)


def decode_call(name, values, fd_table=None):
    entry = SYSCALLS.get(name)
    if entry is None:
        return [_decode_generic(v, fd_table) for v in values]
    spec = entry[1]
    out = []
    for i, value in enumerate(values):
        arg_type = spec[i][1] if i < len(spec) else "int"
        out.append(decode_arg(arg_type, value, fd_table))
    return out


_POINTER_RETURNS = {"mmap", "brk", "shmat"}


def format_call(name, values, retval=None, errno=None, fd_table=None):
    base = f"{name}({', '.join(decode_call(name, values, fd_table))})"
    if retval is None:
        return base
    if errno is not None or retval == -1:
        ename, edesc = ERRNO_NAMES.get(errno, (f"E{errno}", "Unknown error"))
        return f"{base} = -1 {ename} ({edesc})"
    shown = hex(retval) if name in _POINTER_RETURNS and isinstance(retval, int) and retval > 0 else retval
    return f"{base} = {shown}"


class TraceFilter:
    """The -e trace= qualifier surface: names, %classes, !negation."""

    def __init__(self, spec=None):
        self.spec = spec
        self.include_names, self.include_classes = set(), set()
        self.exclude_names, self.exclude_classes = set(), set()
        if spec is None:
            return
        text = str(spec).strip()
        if text in ("", "all", "trace=all"):
            return
        if text.startswith("trace="):
            text = text[len("trace="):]
        for item in text.split(","):
            item = item.strip()
            if not item:
                continue
            negated = item.startswith("!")
            if negated:
                item = item[1:]
            is_class = item.startswith("%")
            token = item[1:] if is_class else item
            if not is_class and token in TRACE_CLASSES:
                is_class = True
            if negated:
                (self.exclude_classes if is_class else self.exclude_names).add(token)
            else:
                (self.include_classes if is_class else self.include_names).add(token)

    def matches(self, name):
        klass = syscall_class(name)
        if name in self.exclude_names or (klass and klass in self.exclude_classes):
            return False
        if not self.include_names and not self.include_classes:
            return True
        return name in self.include_names or (klass is not None and klass in self.include_classes)


def parse_qualifier(spec):
    return TraceFilter(spec)


def qualifier_matches(spec, name):
    return TraceFilter(spec).matches(name)


def _resident(value):
    """One argument value in field form: buffers resident (SIL-07),
    integer scalars as wave scalars (SIL-12), the rest carried plain."""
    if isinstance(value, (bytes, bytearray)):
        return ("bytes", ResidentArray([float(b) for b in bytes(value)],
                                        dtype="uint8"))
    if isinstance(value, int) and not isinstance(value, bool):
        return ("int", WaveScalar(value))
    return ("raw", value)


def _classical(stored):
    kind, payload = stored
    if kind == "bytes":
        return bytes(int(v) & 0xFF for v in payload.to_list())
    if kind == "int":
        return int(payload.classical)
    return payload


class TraceEvent:
    """One trace event: its argument buffer stands resident in the
    holographic store (SIL-07), its scalars as wave scalars (SIL-12),
    and its timestamp is a judged field stamp (SIL-01 / SIL-06)."""

    boundary = PTRACE_BOUNDARY

    def __init__(self, kind, pid, syscall=None, args=(), retval=None,
                 errno=None, judged=None, seq=0):
        self.kind = kind
        self.pid = pid
        self.syscall = syscall
        self._stored_args = [_resident(v) for v in args]
        self.retval = retval
        self.errno = errno
        self._judged = judged
        self.seq = seq

    @property
    def args(self):
        return tuple(_classical(s) for s in self._stored_args)

    @property
    def timestamp(self):
        return self._judged.field_stamp if self._judged is not None else None


class Tracer:
    boundary = PTRACE_BOUNDARY

    def __init__(self, filter_spec=None, fd_table=None):
        self.filter = (filter_spec if isinstance(filter_spec, TraceFilter)
                       else TraceFilter(filter_spec))
        self._clock = FieldClock()                       # SIL-01
        self._queue = FieldStampQueue(clock=self._clock)  # SIL-04 ordering
        self._fds = FieldCache(ttl=None)                # SIL-02 residence
        for fd, path in (fd_table or {}).items():
            self._fds[fd] = path
        self._pending = {}
        self._stats = {}
        self._seq = WaveScalar(1)                        # SIL-12 counter

    @property
    def fd_table(self):
        return dict(self._fds._cache)

    def set_fd(self, fd, path):
        self._fds[fd] = path

    def _emit(self, kind, pid, syscall=None, args=(), retval=None, errno=None):
        seq = int(self._seq.classical)
        self._seq = WaveScalar(seq + 1)
        judged = JudgedTimestamp(guest_stamp=None, clock=self._clock)  # SIL-06
        event = TraceEvent(kind, pid, syscall, args, retval, errno,
                           judged=judged, seq=seq)
        self._queue.put(event)                           # SIL-04 stamp order
        return event

    def attach(self, pid):
        return self._emit("attach", pid)

    def detach(self, pid):
        return self._emit("detach", pid)

    def record_enter(self, pid, name, args=()):
        if not self.filter.matches(name):
            return None
        event = self._emit("enter", pid, name, tuple(args))
        self._pending.setdefault(pid, []).append(event)
        return event

    def record_exit(self, pid, name, retval=0, errno=None, args=None):
        if not self.filter.matches(name):
            return None
        if args is None:
            args = ()
            stack = self._pending.get(pid, [])
            for i in range(len(stack) - 1, -1, -1):
                if stack[i].syscall == name:
                    args = stack.pop(i).args
                    break
        event = self._emit("exit", pid, name, tuple(args), retval, errno)
        row = self._stats.setdefault(
            name, {"calls": WaveScalar(0), "errors": WaveScalar(0)})
        # SIL-12: counters advance as new wave scalars at the next step.
        row["calls"] = WaveScalar(int(row["calls"].classical) + 1)
        if retval == -1 or errno is not None:
            row["errors"] = WaveScalar(int(row["errors"].classical) + 1)
        return event

    def call(self, pid, name, args=(), retval=0, errno=None):
        self.record_enter(pid, name, args)
        return self.record_exit(pid, name, retval, errno, args)

    def events(self, kind=None):
        ordered = [item for _stamp, item in self._queue._items]
        if kind is None:
            return ordered
        return [e for e in ordered if e.kind == kind]

    def format_event(self, event):
        if event.kind == "attach":
            return f"attach(pid={event.pid})"
        if event.kind == "detach":
            return f"detach(pid={event.pid})"
        if event.kind == "enter":
            return format_call(event.syscall, event.args, fd_table=self.fd_table)
        return format_call(event.syscall, event.args, event.retval,
                           event.errno, fd_table=self.fd_table)

    def format_trace(self):
        return "\n".join(self.format_event(e) for e in self.events())

    def stats(self):
        return {name: {"calls": int(row["calls"].classical),
                       "errors": int(row["errors"].classical)}
                for name, row in self._stats.items()}

    def format_stats(self):
        stats = self.stats()
        lines = ["calls errors syscall"]
        total_calls = total_errors = 0
        for name in sorted(stats, key=lambda n: (-stats[n]["calls"], n)):
            row = stats[name]
            lines.append(f"{row['calls']} {row['errors']} {name}")
            total_calls += row["calls"]
            total_errors += row["errors"]
        lines.append(f"{total_calls} {total_errors} total")
        return "\n".join(lines)


def trace_script(script, filter_spec=None, fd_table=None):
    tracer = Tracer(filter_spec, fd_table)
    for item in script:
        if item[0] == "attach":
            tracer.attach(item[1])
        elif item[0] == "detach":
            tracer.detach(item[1])
        elif item[0] == "call":
            _, pid, name, args, retval = item[:5]
            errno = item[5] if len(item) > 5 else None
            tracer.call(pid, name, args, retval, errno)
    return tracer
