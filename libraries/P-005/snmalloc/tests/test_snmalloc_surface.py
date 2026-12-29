import snmallocfield as S
def test_allocate_usable():
 a=S.Allocator(); b=a.allocate(10); assert a.usable_size(b)==16 and a.in_use_count()==1
def test_size_classes():
 assert S.size_class_for(16)==16 and S.size_class_for(17)==32 and S.size_class_for(100)==112
def test_write_read():
 a=S.Allocator(); b=a.allocate(32); a.write(b,b"snmalloc"); assert a.read(b,8)==b"snmalloc"
def test_free():
 a=S.Allocator(); b=a.allocate(32); a.free(b); assert a.in_use_count()==0 and a.bytes_in_use()==0
def test_remote_free_queued():
 a=S.Allocator(); b=a.allocate(32); a.free_remote(b); assert a.in_use_count()==1 and a.remote_queue_count()==1
def test_flush_remote():
 a=S.Allocator(); b=a.allocate(32); c=a.allocate(32); a.free_remote(b); a.free_remote(c); assert a.flush_remote()==2 and a.in_use_count()==0 and a.stats()["remote_freed"]==2
def test_zeroed():
 a=S.Allocator(); b=a.allocate_zeroed(64); assert a.read(b)==bytes(64)
def test_realloc_preserves():
 a=S.Allocator(); b=a.allocate(16); a.write(b,b"data"); nb=a.reallocate(b,128); assert a.read(nb,4)==b"data" and a.usable_size(nb)==128
def test_bytes_in_use():
 a=S.Allocator(); a.allocate(10); a.allocate(100); assert a.bytes_in_use()==16+112
def test_stats():
 a=S.Allocator(); a.allocate(16); st=a.stats(); assert st["total_allocations"]==1 and st["in_use"]==1 and st["remote_queued"]==0
def test_alloc_aliases():
 a=S.Allocator(); b=a.alloc(20); c=a.alloc_zeroed(20); assert a.usable_size(b)==32 and a.usable_size(c)==32
def test_size_class_method():
 a=S.Allocator(); assert a.size_class(1)==16 and a.size_class(200)==224
