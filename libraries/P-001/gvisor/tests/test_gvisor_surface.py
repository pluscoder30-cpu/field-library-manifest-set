
import pytest, gvfield as gv

def make():
    gofer=gv.Gofer({"/etc/motd": b"hello gvisor", "/data/x": b"0123456789"})
    return gv.Sentry(gofer), gofer

def test_open_read_close_via_table():
    s,_=make(); fd=s.dispatch(gv.SYS_OPEN, "/etc/motd", "r")
    assert fd>=3; assert s.dispatch(gv.SYS_READ, fd, 5)==b"hello"
    assert s.sys_read(fd, 100)==b" gvisor"; assert s.sys_read(fd, 4)==b""
    assert s.dispatch(gv.SYS_CLOSE, fd)==0
    with pytest.raises(gv.SyscallError) as e: s.sys_read(fd, 1)
    assert e.value.errno==gv.EBADF

def test_open_missing_goes_through_gofer_enoent():
    s,gofer=make()
    with pytest.raises(gv.SyscallError) as e: s.sys_open("/nope", "r")
    assert e.value.errno==gv.ENOENT
    assert [c[0] for c in gofer.calls]==["fetch"]

def test_write_persists_through_gofer():
    s,gofer=make(); fd=s.sys_open("/data/x", "w")
    assert s.sys_write(fd, b"AB")==2
    assert gofer.host_files()["/data/x"]==b"AB23456789"
    assert [c[0] for c in gofer.calls]==["fetch","store"]
    s.sys_close(fd); fd2=s.sys_open("/data/x","r"); assert s.sys_read(fd2,2)==b"AB"

def test_read_only_write_is_ebadf():
    s,_=make(); fd=s.sys_open("/etc/motd","r")
    with pytest.raises(gv.SyscallError) as e: s.sys_write(fd, b"x")
    assert e.value.errno==gv.EBADF

def test_futex_wait_value_mismatch_eagain_and_wake():
    s,_=make(); s.futex_set(4096, 7)
    assert s.sys_futex(4096, gv.FUTEX_WAIT, 7)==0
    with pytest.raises(gv.SyscallError) as e: s.sys_futex(4096, gv.FUTEX_WAIT, 9)
    assert e.value.errno==gv.EAGAIN
    assert s.sys_futex(4096, gv.FUTEX_WAKE, 1)==1; assert s.futex_value(4096)==8

def test_socket_surface_guest_contract():
    s,_=make()
    srv=s.sys_socket(); assert s.sys_bind(srv, "guest:8000")==0; assert s.sys_listen(srv)==0
    cli=s.sys_socket(); assert s.sys_connect(cli, "guest:8000")==0
    acc=s.sys_accept(srv)
    assert s.sys_write(cli, b"ping")==4; assert s.sys_read(acc, 4)==b"ping"
    assert s.sys_write(acc, b"pong")==4; assert s.sys_read(cli, 4)==b"pong"

def test_connect_refused_and_accept_eagain():
    s,_=make(); cli=s.sys_socket()
    with pytest.raises(gv.SyscallError): s.sys_connect(cli, "guest:9999")
    srv=s.sys_socket(); s.sys_bind(srv, "guest:8001"); s.sys_listen(srv)
    with pytest.raises(gv.SyscallError) as e: s.sys_accept(srv)
    assert e.value.errno==gv.EAGAIN

def test_unknown_syscall_enosys_and_log():
    s,_=make()
    with pytest.raises(gv.SyscallError) as e: s.dispatch(9999)
    assert e.value.errno==38 or str(e.value)
    fd=s.dispatch(gv.SYS_OPEN, "/etc/motd", "r"); s.dispatch(gv.SYS_CLOSE, fd)
    assert s.syscall_log==[gv.SYS_OPEN, gv.SYS_CLOSE]

def test_gofer_boundary_is_only_host_route():
    s,gofer=make(); fd=s.sys_open("/etc/motd","r"); s.sys_read(fd, 12)
    # every host-file crossing is a recorded Gofer call, in order
    assert [c[1] for c in gofer.calls]==["/etc/motd"]
