import valgrindfield as V
def test_clean_store_load():
 m=V.Machine(); a=m.malloc(8); assert m.store(a,b"12345678") is True; assert m.load(a,8)==b"12345678"; assert m.errors()==[]
def test_invalid_write_unallocated():
 m=V.Machine(); assert m.store(100,b"x") is False; assert m.errors()==["Invalid write of size 1 at 100"]
def test_invalid_read_after_free():
 m=V.Machine(); a=m.malloc(4); m.store(a,b"abcd"); m.free(a); assert m.load(a,4) is None; assert m.error_count()==1 and "Invalid read" in m.errors()[0]
def test_uninitialised_load():
 m=V.Machine(); a=m.malloc(4); m.load(a,4); assert m.errors()==["Use of uninitialised value at 0"]
def test_defined_after_store():
 m=V.Machine(); a=m.malloc(4); m.store_undefined(a,4); m.load(a,4); assert m.error_count()==1; m.store(a,b"wxyz"); m.load(a,4); assert m.error_count()==1
def test_copy_propagates_undefined():
 m=V.Machine(); a=m.malloc(4); b=m.malloc(4); m.copy(b,a,4); m.load(b,4); assert m.errors()==["Use of uninitialised value at 4"]
def test_copy_defined_clean():
 m=V.Machine(); a=m.malloc(4); b=m.malloc(4); m.store(a,b"data"); assert m.copy(b,a,4) is True; assert m.load(b,4)==b"data" and m.errors()==[]
def test_invalid_free():
 m=V.Machine(); a=m.malloc(4); assert m.free(a) is True; assert m.free(a) is False; assert m.errors()==["Invalid free() at 0"]
def test_leak_still_reachable():
 m=V.Machine(); a=m.malloc(16); b=m.malloc(8); m.free(b); lc=m.leak_check(); assert lc=={"definitely_lost_bytes":0,"still_reachable_bytes":16,"live_blocks":1}
def test_leak_definitely_lost():
 m=V.Machine(); a=m.malloc(16); m.lose_root(a); lc=m.leak_check(); assert lc["definitely_lost_bytes"]==16 and lc["still_reachable_bytes"]==0
def test_heap_peak():
 m=V.Machine(); a=m.malloc(16); b=m.malloc(16); m.free(a); assert m.heap_bytes()==16 and m.peak_heap_bytes()==32
def test_stats():
 m=V.Machine(); a=m.malloc(4); m.store(a,b"ab"); m.load(a,2); st=m.stats(); assert st["loads"]==1 and st["stores"]==1 and st["errors"]==0 and st["heap_bytes"]==4
