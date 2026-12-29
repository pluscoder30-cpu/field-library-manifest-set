import tcmallocfield as T
def test_malloc_usable():
 a=T.TCMalloc(); b=a.malloc(10); assert a.usable_size(b)==16 and a.requested_size(b)==10 and a.is_live(b)
def test_size_classes():
 assert T.size_class_for(1)==8 and T.size_class_for(8)==8 and T.size_class_for(9)==16 and T.size_class_for(100)==112 and T.size_class_for(512)==512 and T.size_class_for(513)==4096
def test_calloc_zeroed():
 a=T.TCMalloc(); b=a.calloc(4,8); assert a.read(b,32)==bytes(32) and a.usable_size(b)==32
def test_write_read():
 a=T.TCMalloc(); b=a.malloc(16); a.write(b,b"hello"); assert a.read(b,5)==b"hello" and a.read(b,3,2)==b"llo"
def test_free():
 a=T.TCMalloc(); b=a.malloc(8); assert a.free(b) is True and a.free(b) is False and a.is_live(b) is False
def test_read_freed_raises():
 a=T.TCMalloc(); b=a.malloc(8); a.free(b)
 try:
  a.read(b,1); assert False
 except RuntimeError: pass
def test_realloc_preserves():
 a=T.TCMalloc(); b=a.malloc(8); a.write(b,b"abcdefgh"); nb=a.realloc(b,32); assert a.read(nb,8)==b"abcdefgh" and a.usable_size(nb)==32 and a.is_live(b) is False
def test_realloc_shrink():
 a=T.TCMalloc(); b=a.malloc(32); a.write(b,b"0123456789"); nb=a.realloc(b,8); assert a.read(nb,8)==b"01234567"
def test_stats():
 a=T.TCMalloc(); x=a.malloc(10); y=a.malloc(20); a.free(x); st=a.stats(); assert st=={"allocations":2,"frees":1,"live_blocks":1,"bytes_in_use":24,"bytes_requested":20}
def test_thread_cache():
 a=T.TCMalloc(); tc=T.ThreadCache(a,3); b=tc.malloc(16); assert tc.free(b) is True; assert tc.stats()=={"thread_id":3,"served":1,"returned":1}
def test_large_alloc():
 a=T.TCMalloc(); b=a.malloc(5000); assert a.usable_size(b)==8192
def test_size_guard():
 try:
  T.size_class_for(0); assert False
 except ValueError: pass
