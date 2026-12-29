import hoardfield as H
def test_malloc_handles_and_sizes():
 h=H.Hoard(2,128); a=h.malloc(0,8); b=h.malloc(0,16); assert a!=b and h.allocation_size(a)==8 and h.allocation_size(b)==16
def test_calloc():
 h=H.Hoard(2,128); a=h.calloc(1,4,8); assert h.allocation_size(a)==32
def test_free_and_bad_handle():
 h=H.Hoard(2,128); a=h.malloc(0,8); assert h.free(a) and not h.free(a) and not h.free(999)
def test_oversize_returns_none(): assert H.Hoard(2,64).malloc(0,128) is None
def test_empty_superblock_goes_global():
 h=H.Hoard(2,128); a=h.malloc(0,8); sid=h.allocation_superblock(a); assert h.global_superblocks()==[]; h.free(a); assert h.global_superblocks()==[sid]
def test_global_superblock_claimed_by_other_heap():
 h=H.Hoard(2,128); a=h.malloc(0,8); sid=h.allocation_superblock(a); h.free(a); b=h.malloc(1,8); assert h.allocation_superblock(b)==sid and h.heap_superblocks(1)==[sid]
def test_second_superblock_when_full():
 h=H.Hoard(1,64); h.malloc(0,64); h.malloc(0,8); assert h.stats()["superblocks"]==2
def test_realloc():
 h=H.Hoard(2,128); a=h.malloc(0,8); b=h.realloc(a,32); assert b is not None and h.allocation_size(b)==32 and h.allocation_size(a) is None
def test_realloc_bad(): assert H.Hoard(2,128).realloc(99,8) is None
def test_stats():
 h=H.Hoard(2,128); h.malloc(0,16); s=h.stats(); assert s["processors"]==2 and s["live_allocations"]==1 and s["used_bytes"]==16 and s["superblocks"]==1
def test_processor_range():
 h=H.Hoard(2,128)
 try: h.malloc(2,8); assert False
 except ValueError: pass
def test_version(): assert H.VERSION=="3.13"
