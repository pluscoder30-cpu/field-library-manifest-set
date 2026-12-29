import heapallocatorsfield as H
def test_allocate_offsets_aligned():
 h=H.Heap(128); a=h.allocate(8); b=h.allocate(16); assert (a,b)==(0,8)
def test_allocate_splits_block():
 h=H.Heap(64); h.allocate(16); assert h.blocks()==[(0,16,False),(16,48,True)]
def test_free_and_reuse():
 h=H.Heap(64); a=h.allocate(16); assert h.free(a); assert h.allocate(8)==0
def test_coalescing():
 h=H.Heap(64); a=h.allocate(16); b=h.allocate(16); h.free(a); h.free(b); assert h.blocks()==[(0,64,True)]
def test_full_heap_returns_none():
 h=H.Heap(16); assert h.allocate(16)==0 and h.allocate(8) is None
def test_realloc_shrink_splits():
 h=H.Heap(64); a=h.allocate(32); assert h.realloc(a,8)==0 and h.allocated_size(0)==8 and h.blocks()[1]==(8,56,True)
def test_realloc_grow_in_place():
 h=H.Heap(64); a=h.allocate(16); assert h.realloc(a,32)==0 and h.allocated_size(0)==32
def test_realloc_move():
 h=H.Heap(96); a=h.allocate(16); b=h.allocate(16); assert h.realloc(a,32)==32 and h.allocated_size(32)==32
def test_realloc_bad_offset(): assert H.Heap(64).realloc(8,16) is None
def test_free_bad_and_double():
 h=H.Heap(64); assert not h.free(8); a=h.allocate(8); assert h.free(a) and not h.free(a)
def test_stats():
 h=H.Heap(64); h.allocate(16); s=h.stats(); assert s=={"capacity":64,"used":16,"free":48,"largest_free":48,"blocks":2}
def test_align_up(): assert H.align_up(1)==8 and H.align_up(8)==8 and H.align_up(9)==16
def test_invalid_size():
 h=H.Heap(64)
 try: h.allocate(0); assert False
 except ValueError: pass
