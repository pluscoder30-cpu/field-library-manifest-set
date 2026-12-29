
import pytest
import stracefield as st

PID = 4242


def test_attach_enter_exit_stream():
    tr = st.Tracer()
    tr.attach(PID)
    tr.call(PID, "getpid", (), PID)
    kinds = [e.kind for e in tr.events()]
    assert kinds == ["attach", "enter", "exit"]
    ev = tr.events("exit")[0]
    assert ev.syscall == "getpid" and ev.retval == PID and ev.pid == PID


def test_event_order_and_timestamps():
    tr = st.trace_script([
        ("attach", PID),
        ("call", PID, "read", (3, b"hi", 2), 2),
        ("call", PID, "write", (1, b"hi", 2), 2),
        ("call", PID, "close", (3,), 0),
    ])
    events = tr.events()
    assert [e.seq for e in events] == sorted(e.seq for e in events)
    stamps = [e.timestamp for e in events]
    assert all(b > a for a, b in zip(stamps, stamps[1:]))
    assert [e.syscall for e in tr.events("enter")] == ["read", "write", "close"]


def test_decode_fd_and_path():
    assert st.decode_arg("fd", 3) == "3"
    assert st.decode_arg("fd", 3, {3: "/tmp/data"}) == "3</tmp/data>"
    assert st.decode_arg("dirfd", -100) == "AT_FDCWD"
    assert st.decode_arg("path", "/tmp/data") == '"/tmp/data"'
    assert st.decode_path('a"b') == '"a\\"b"'


def test_decode_memory():
    assert st.decode_memory(None) == "NULL"
    assert st.decode_memory(0) == "NULL"
    assert st.decode_memory(0x7F00) == "0x7f00"
    assert st.decode_arg("buf", b"hello") == '"hello"'


def test_decode_signals():
    assert st.decode_signal(2) == "SIGINT"
    assert st.decode_signal(9) == "SIGKILL"
    assert st.decode_call("kill", (123, 15)) == ["123", "SIGTERM"]
    assert st.decode_call("rt_sigaction", (2, 0, 0, 8))[0] == "SIGINT"


def test_decode_flags():
    assert st.decode_open_flags(0) == "O_RDONLY"
    assert st.decode_open_flags(0o1101) == "O_WRONLY|O_TRUNC|O_CREAT"
    assert st.decode_prot_flags(0) == "PROT_NONE"
    assert st.decode_prot_flags(3) == "PROT_READ|PROT_WRITE"


def test_format_openat_and_error():
    line = st.format_call("openat", (-100, "/tmp/x", 0, 0), retval=3)
    assert line == 'openat(AT_FDCWD, "/tmp/x", O_RDONLY, 0) = 3'
    err = st.format_call("openat", (-100, "/nope", 0, 0), retval=-1, errno=2)
    assert err == 'openat(AT_FDCWD, "/nope", O_RDONLY, 0) = -1 ENOENT (No such file or directory)'


def test_format_mmap_pointer_return():
    line = st.format_call("mmap", (0, 4096, 3, 0x22, -1, 0), retval=0x7F000000)
    assert line == "mmap(NULL, 4096, PROT_READ|PROT_WRITE, 34, -1, 0) = 0x7f000000"


def test_filter_by_name_and_class():
    assert st.qualifier_matches("trace=file", "openat")
    assert not st.qualifier_matches("trace=file", "read")
    assert st.qualifier_matches("trace=%desc", "read")
    assert st.qualifier_matches("trace=read,write", "write")
    assert not st.qualifier_matches("trace=read,write", "close")
    assert st.qualifier_matches(None, "futex")
    assert st.qualifier_matches("trace=all", "kill")


def test_filter_negation():
    assert not st.qualifier_matches("trace=!close", "close")
    assert st.qualifier_matches("trace=!close", "read")
    assert not st.qualifier_matches("trace=!%memory", "mmap")
    assert st.qualifier_matches("trace=!%memory", "read")
    f = st.parse_qualifier("trace=file,!open")
    assert f.matches("openat") and not f.matches("open")


def test_tracer_filter_applies_to_stream_and_stats():
    tr = st.trace_script([
        ("attach", 7),
        ("call", 7, "openat", (-100, "/a", 0, 0), 3),
        ("call", 7, "read", (3, b"x", 1), 1),
        ("call", 7, "close", (3,), 0),
    ], filter_spec="trace=file")
    assert [e.syscall for e in tr.events("enter")] == ["openat"]
    assert tr.stats() == {"openat": {"calls": 1, "errors": 0}}


def test_enter_exit_pairing_carries_args():
    tr = st.Tracer()
    tr.attach(9)
    tr.record_enter(9, "read", (5, b"abc", 3))
    ev = tr.record_exit(9, "read", 3)
    assert ev.args == (5, b"abc", 3)
    assert tr.format_event(ev) == 'read(5, "abc", 3) = 3'


def test_format_trace_lines():
    tr = st.Tracer(fd_table={3: "/tmp/data"})
    tr.attach(11)
    tr.call(11, "read", (3, b"hi", 2), 2)
    lines = tr.format_trace().splitlines()
    assert lines[0] == "attach(pid=11)"
    assert lines[1] == 'read(3</tmp/data>, "hi", 2)'
    assert lines[2] == 'read(3</tmp/data>, "hi", 2) = 2'


def test_statistics_counts_and_errors():
    tr = st.trace_script([
        ("call", 5, "read", (3, b"a", 1), 1),
        ("call", 5, "read", (3, b"", 1), -1, 9),
        ("call", 5, "write", (1, b"a", 1), 1),
    ])
    assert tr.stats() == {"read": {"calls": 2, "errors": 1},
                          "write": {"calls": 1, "errors": 0}}
    text = tr.format_stats()
    assert text.splitlines()[0] == "calls errors syscall"
    assert "2 1 read" in text and "3 1 total" in text


def test_classes_cover_common_surface():
    assert st.syscall_class("openat") == "file"
    assert st.syscall_class("read") == "desc"
    assert st.syscall_class("mmap") == "memory"
    assert st.syscall_class("socket") == "network"
    assert st.syscall_class("kill") == "signal"
    assert st.syscall_class("execve") == "process"
    assert st.syscall_class("futex") == "ipc"
    assert "openat" in st.TRACE_CLASSES["file"]
    assert st.syscall_class("not_a_syscall") is None


def test_unknown_syscall_generic_decode():
    assert st.format_call("customcall", (1, "x", None), retval=0) == 'customcall(1, "x", NULL) = 0'
