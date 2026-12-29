import freebsdfield as k
def test_vfs_roundtrip():
    kn=k.new_kernel(); kn.vfs.create("/a.txt", b"hello"); assert kn.vfs.read("/a.txt")==b"hello"
    kn.vfs.write("/a.txt", b"Y", 1); assert kn.vfs.read("/a.txt")==b"hYllo"; assert kn.vfs.listdir("/")==["/a.txt"]
def test_syscall_surface():
    kn=k.new_kernel(); assert kn.syscall("getpid")==100; kn.syscall("write","/f",b"data"); assert kn.syscall("read","/f",0,4)==b"data"; kn.syscall("mkdir","/d"); assert "/d" in kn.vfs.dirs; kn.syscall("unlink","/f"); assert kn.vfs.listdir("/")==[]
def test_ule_priority_lower_wins():
    kn=k.new_kernel(); a=kn.create_thread("low",200); b=kn.create_thread("high",50); c=kn.create_thread("mid",100)
    assert kn.schedule()==b.tid; assert kn.schedule()==b.tid; kn.exit_thread(b.tid); assert kn.schedule()==c.tid; assert kn.tick_count==3
def test_ule_tiebreak_lowest_tid():
    kn=k.new_kernel(); a=kn.create_thread("a",100); b=kn.create_thread("b",100); assert kn.schedule()==a.tid
def test_mm_pages():
    kn=k.new_kernel(); ids=kn.mmap_page(8192); assert len(ids)==2; assert kn.page_count()==2; kn.free_pages(ids[:1]); assert kn.page_count()==1; kn.free_pages(ids[1:]); assert kn.page_count()==0
def test_mm_single_page_default():
    kn=k.new_kernel(); ids=kn.mmap_page(); assert len(ids)==1
def test_no_ready_threads():
    kn=k.new_kernel(); assert kn.schedule() is None
def test_vfs_offset_write():
    kn=k.new_kernel(); kn.vfs.create("/x", b"0000"); kn.vfs.write("/x", b"ab", 4); assert kn.vfs.read("/x")==b"0000ab"
def test_syscall_open_creates():
    kn=k.new_kernel(); assert kn.syscall("open","/new")== "/new"; assert kn.vfs.read("/new")==b""
