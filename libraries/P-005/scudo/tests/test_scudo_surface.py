import scudofield as S
def test_allocate_usable_size_class():
 a=S.Allocator(); b=a.allocate(10); assert a.usable_size(b)==16 and a.in_use_count()==1
def test_size_class_rounding():
 assert S.size_class_for(1)==8 and S.size_class_for(8)==8 and S.size_class_for(9)==16 and S.size_class_for(100)==128
def test_write_read():
 a=S.Allocator(); b=a.allocate(16); a.write(b,b"hello"); assert a.read(b,5)==b"hello"
def test_free_quarantine():
 a=S.Allocator(quarantine_capacity=4); b=a.allocate(16); a.free(b); assert a.in_use_count()==0 and a.quarantine_count()==1 and a.bytes_in_use()==0
def test_quarantine_capacity():
 a=S.Allocator(quarantine_capacity=2); ids=[a.allocate(8) for _ in range(3)]
 for i in ids: a.free(i)
 assert a.quarantine_count()==2
def test_calloc_zeroed():
 a=S.Allocator(); b=a.allocate_zeroed(4,8); assert a.usable_size(b)==32 and a.read(b)==bytes(32)
def test_realloc_preserves():
 a=S.Allocator(); b=a.allocate(8); a.write(b,b"abcd"); nb=a.reallocate(b,32); assert a.read(nb,4)==b"abcd" and a.usable_size(nb)==32
def test_bytes_in_use():
 a=S.Allocator(); a.allocate(10); a.allocate(20); assert a.bytes_in_use()==16+32
def test_stats():
 a=S.Allocator(); b=a.allocate(16); a.free(b); st=a.stats(); assert st["total_allocations"]==1 and st["in_use"]==0 and st["quarantine"]==1
def test_malloc_alias():
 a=S.Allocator(); b=a.malloc(24); assert a.usable_size(b)==32
def test_large_allocation():
 a=S.Allocator(); b=a.allocate(100000); assert a.usable_size(b)==100000
def test_many_allocations():
 a=S.Allocator(); ids=[a.allocate(16) for _ in range(5)]; assert a.in_use_count()==5 and len(set(ids))==5
