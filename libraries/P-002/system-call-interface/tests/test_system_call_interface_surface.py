import syscallfield as sc

def k(): return sc.Kernel(pid=4242)

def test_call_table_documented():
    t=k().call_table()
    assert (0,"read") in t and (1,"write") in t and (2,"open") in t and (3,"close") in t and (39,"getpid") in t
    assert t==sorted(t)

def test_unknown_call_enosys():
    assert k().syscall(9999)==-sc.ENOSYS

def test_register_and_lookup():
    kk=k(); fn=lambda: 77
    assert kk.register_handler(500, fn)==0 and kk.lookup(500) is fn and kk.syscall(500)==77
    assert kk.lookup(5000) is None

def test_getpid():
    assert k().sys_getpid()==4242 and k().syscall(sc.SYS_getpid)==4242

def test_open_missing_enoent_and_create():
    kk=k(); assert kk.sys_open("/nope", sc.O_RDONLY)==-sc.ENOENT
    fd=kk.sys_open("/f", sc.O_CREAT|sc.O_RDWR); assert fd==3

def test_write_read_roundtrip():
    kk=k(); fd=kk.sys_open("/f", sc.O_CREAT|sc.O_RDWR)
    assert kk.sys_write(fd, b"hello")==5
    assert kk.sys_lseek(fd, 0, sc.SEEK_SET)==0
    assert kk.sys_read(fd, 5)==b"hello" and kk.sys_read(fd, 5)==b""

def test_write_readonly_ebadf():
    kk=k(); fd=kk.sys_open("/f", sc.O_CREAT|sc.O_RDONLY); assert kk.sys_write(fd, b"x")==-sc.EBADF

def test_close_and_bad_fd():
    kk=k(); fd=kk.sys_open("/f", sc.O_CREAT|sc.O_RDWR); assert kk.sys_close(fd)==0
    assert kk.sys_close(fd)==-sc.EBADF and kk.sys_read(fd,1)==-sc.EBADF and kk.sys_write(99,b"x")==-sc.EBADF

def test_lowest_free_fd_reuse():
    kk=k(); a=kk.sys_open("/a", sc.O_CREAT|sc.O_RDWR); b=kk.sys_open("/b", sc.O_CREAT|sc.O_RDWR)
    assert (a,b)==(3,4); kk.sys_close(a); assert kk.sys_open("/c", sc.O_CREAT|sc.O_RDWR)==3

def test_trunc_and_append():
    kk=k(); fd=kk.sys_open("/f", sc.O_CREAT|sc.O_RDWR); kk.sys_write(fd,b"abcdef"); kk.sys_close(fd)
    fd=kk.sys_open("/f", sc.O_RDWR|sc.O_TRUNC); assert kk.sys_read(fd,9)==b""; kk.sys_close(fd)
    fd=kk.sys_open("/f", sc.O_RDWR|sc.O_APPEND); kk.sys_write(fd,b"xy"); kk.sys_lseek(fd,0,sc.SEEK_SET); assert kk.sys_read(fd,9)==b"xy"

def test_lseek_positions():
    kk=k(); fd=kk.sys_open("/f", sc.O_CREAT|sc.O_RDWR); kk.sys_write(fd,b"0123456789")
    assert kk.sys_lseek(fd,2,sc.SEEK_SET)==2 and kk.sys_read(fd,3)==b"234"
    assert kk.sys_lseek(fd,1,sc.SEEK_CUR)==6 and kk.sys_lseek(fd,-3,sc.SEEK_END)==7
    assert kk.sys_lseek(fd,0,99)==-sc.EINVAL

def test_pipe_roundtrip():
    kk=k(); r,w=kk.sys_pipe(); assert kk.sys_write(w,b"ping")==4 and kk.sys_read(r,4)==b"ping"

def test_dup_shares_file():
    kk=k(); fd=kk.sys_open("/f", sc.O_CREAT|sc.O_RDWR); kk.sys_write(fd,b"ab")
    d=kk.sys_dup(fd); assert d>fd; kk.sys_lseek(fd,0,sc.SEEK_SET); assert kk.sys_read(d,2)==b"ab"
    assert kk.sys_dup(99)==-sc.EBADF

def test_stdout_console():
    kk=k(); assert kk.sys_write(1,b"out")==3 and kk.stdout_data()==b"out"
    assert kk.sys_write(0,b"x")==-sc.EBADF

def test_copy_in_out_and_fault():
    kk=k(); addr=kk.memory.alloc(b"user-data")
    assert kk.copy_in(addr,4)==b"user" and kk.copy_out(addr,b"kernel!")==7 and kk.copy_in(addr,7)==b"kernel!"
    kk.memory.protect(addr); assert kk.copy_in(addr,1)==-sc.EFAULT and kk.copy_out(addr,b"x")==-sc.EFAULT
    assert kk.copy_in(123456,1)==-sc.EFAULT

def test_dispatch_log_order_and_results():
    kk=k(); kk.sys_getpid(); kk.syscall(9999); fd=kk.sys_open("/f", sc.O_CREAT|sc.O_RDWR)
    log=kk.dispatch_log(); assert [e[0] for e in log]==[39,9999,2] and log[1][2]==-sc.ENOSYS and log[2][2]==fd

def test_signal_pending_blocked_delivery():
    kk=k(); got=[]
    kk.sys_sigaction(sc.SIGUSR1, lambda s: got.append(s))
    kk.sys_sigprocmask(sc.SIG_BLOCK, [sc.SIGUSR1]); assert kk.blocked_mask()==[sc.SIGUSR1]
    assert kk.send_signal(sc.SIGUSR1)==0 and kk.pending_signals()==[sc.SIGUSR1]
    assert kk.deliver_signals()==[] and got==[]
    old=kk.sys_sigprocmask(sc.SIG_UNBLOCK, [sc.SIGUSR1]); assert old=={sc.SIGUSR1}
    assert kk.deliver_signals()==[sc.SIGUSR1] and got==[sc.SIGUSR1] and kk.pending_signals()==[]

def test_sigkill_not_blockable_and_kill_surface():
    kk=k(); kk.sys_sigprocmask(sc.SIG_BLOCK,[sc.SIGKILL]); kk.send_signal(sc.SIGKILL)
    assert kk.deliver_signals()==[sc.SIGKILL]
    assert kk.sys_kill(9999, sc.SIGTERM)==-sc.EPERM and kk.sys_kill(4242, sc.SIGTERM)==0

def test_fd_table_surface():
    kk=k(); fd=kk.sys_open("/f", sc.O_CREAT|sc.O_RDWR)
    t=kk.fd_table(); assert t[0]==("console","stdin") and t[fd]==("file","/f")
    kk.sys_close(fd); assert fd not in kk.fd_table()
