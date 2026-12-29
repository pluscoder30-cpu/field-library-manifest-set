import mimallocfield as M
def test_version(): assert M.VERSION=="2.1.7"
def test_usable(): assert M.usable_size(8)==8 and M.usable_size(9)==16 and M.usable_size(1)==8
def test_usable_invalid():
 try: M.usable_size(0); assert False
 except ValueError: pass
def test_malloc_free():
 m=M.Mimalloc(); h=m.malloc(10); assert m.allocation_usable(h)==16 and m.free(h) and not m.free(h)
def test_calloc():
 m=M.Mimalloc(); h=m.calloc(4,4); assert m.allocation_usable(h)==16
def test_realloc():
 m=M.Mimalloc(); h=m.malloc(8); assert m.realloc(h,20)==h and m.allocation_usable(h)==24 and m.realloc(999,8) is None
def test_aligned():
 m=M.Mimalloc(); h=m.aligned_alloc(16,32); assert m.allocation_usable(h)==32
def test_aligned_invalid():
 m=M.Mimalloc()
 try: m.aligned_alloc(12,8); assert False
 except ValueError: pass
def test_stats():
 m=M.Mimalloc(); m.malloc(8); m.malloc(16); assert m.stats()=={"allocated":24,"live":2}
def test_free_stats():
 m=M.Mimalloc(); h=m.malloc(8); m.free(h); assert m.stats()["allocated"]==0
def test_handles_unique():
 m=M.Mimalloc(); assert m.malloc(8)!=m.malloc(8)
def test_large():
 m=M.Mimalloc(); h=m.malloc(1000); assert m.allocation_usable(h)==1000
