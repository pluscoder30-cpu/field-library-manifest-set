import xnufield as x, pytest
def test_port_create_rights():
    k=x.new_kernel(); p=k.create_port(); assert k.port_rights(p)=={"receive":1,"send":0,"send_once":0}
    assert k.make_send_right(p)==1; assert k.make_send_right(p)==2; assert k.port_rights(p)["send"]==2
def test_send_receive_fifo():
    k=x.new_kernel(); p=k.create_port(); k.make_send_right(p)
    k.send_msg(p,b"first",label=1); k.send_msg(p,b"second",label=2)
    assert k.port_queue_len(p)==2; m=k.receive_msg(p); assert (m.data,m.label)==(b"first",1)
    m=k.receive_msg(p); assert (m.data,m.label)==(b"second",2); assert k.msg_sent==2 and k.msg_received==2
def test_receive_empty_none():
    k=x.new_kernel(); p=k.create_port(); assert k.receive_msg(p) is None
def test_send_requires_right():
    k=x.new_kernel(); p=k.create_port()
    with pytest.raises(ValueError): k.send_msg(p,b"x")
def test_send_once_consumed():
    k=x.new_kernel(); p=k.create_port(); k.make_send_once_right(p)
    k.send_msg(p,b"once",send_once=True); assert k.port_rights(p)["send_once"]==0
    with pytest.raises(ValueError): k.send_msg(p,b"twice",send_once=True)
    assert k.receive_msg(p).data==b"once"
def test_destroy_port():
    k=x.new_kernel(); p=k.create_port(); k.make_send_right(p); k.send_msg(p,b"gone"); k.destroy_port(p)
    with pytest.raises(KeyError): k.port_rights(p)
def test_scheduler_higher_priority_wins():
    k=x.new_kernel(); t=k.create_task("t"); a=k.create_thread(t.tid,"low",10); b=k.create_thread(t.tid,"high",80); c=k.create_thread(t.tid,"mid",40)
    assert k.schedule()==b.tid; k.exit_thread(b.tid); assert k.schedule()==c.tid; assert k.tick_count==2
def test_scheduler_tiebreak_lowest_tid():
    k=x.new_kernel(); t=k.create_task("t"); a=k.create_thread(t.tid,"a",31); b=k.create_thread(t.tid,"b",31); assert k.schedule()==a.tid
def test_task_threads_and_terminate():
    k=x.new_kernel(); t=k.create_task("t"); a=k.create_thread(t.tid,"a"); b=k.create_thread(t.tid,"b")
    assert k.task_threads(t.tid)==[a.tid,b.tid]; k.terminate_task(t.tid); assert k.schedule() is None; assert t.state=="dead"
def test_vm_allocate_entries_pages():
    k=x.new_kernel(); t=k.create_task("t"); a=k.vm_allocate(t.tid,8192); assert a==4096; assert k.vm_map_entries(t.tid)==[(4096,8192)]; assert k.vm_resident_pages(t.tid)==2
    b=k.vm_allocate(t.tid,4096); assert b==12288; assert k.vm_resident_pages(t.tid)==3
def test_vm_write_read():
    k=x.new_kernel(); t=k.create_task("t"); a=k.vm_allocate(t.tid,4096); k.vm_write(t.tid,a,b"hello xnu"); assert k.vm_read(t.tid,a,9)==b"hello xnu"; assert k.vm_read(t.tid,a+6,3)==b"xnu"
def test_vm_deallocate():
    k=x.new_kernel(); t=k.create_task("t"); a=k.vm_allocate(t.tid,4096); k.vm_deallocate(t.tid,a); assert k.vm_map_entries(t.tid)==[]; assert k.vm_resident_pages(t.tid)==0
    with pytest.raises(ValueError): k.vm_deallocate(t.tid,a)
def test_bsd_process_table_and_fork():
    k=x.new_kernel(); p=k.create_process("init"); assert p.pid==100; assert k.syscall("getpid")==100
    child=k.syscall("fork"); assert child==101; assert k.process_list()==[100,101]; assert k.get_process(101).name=="init-child"
def test_bsd_syscall_file_surface():
    k=x.new_kernel(); k.create_process("sh"); k.syscall("write","/f",b"data"); assert k.syscall("read","/f",0,4)==b"data"
    k.syscall("mkdir","/d"); assert "/d" in k.dirs; k.syscall("open","/g"); assert k.syscall("read","/g")==b""; k.syscall("unlink","/f"); assert "/f" not in k.files
def test_bsd_exit_and_kill_and_unknown():
    k=x.new_kernel(); a=k.create_process("a"); b=k.create_process("b")
    k.syscall("kill",a.pid); assert k.process_list()==[b.pid]
    with pytest.raises(ValueError): k.syscall("nosuch")
    k.syscall("exit",b.pid); assert k.process_list()==[]
