import dlmallocfield as D
def test_alloc_offsets():
 a=D.Allocator(128); assert a.dlmalloc(8)==0; assert a.dlmalloc(16)==8
def test_alloc_align():
 a=D.Allocator(128); a.dlmalloc(9); assert a.dlmalloc(8)==16
def test_free_reuse():
 a=D.Allocator(64); x=a.dlmalloc(16); assert a.dlfree(x) is True; assert a.dlmalloc(16)==x
def test_free_unknown():
 a=D.Allocator(64); assert a.dlfree(999) is False
def test_exhaust():
 a=D.Allocator(32); assert a.dlmalloc(32)==0; assert a.dlmalloc(8) is None
def test_realloc_grow():
 a=D.Allocator(256); x=a.dlmalloc(16); y=a.dlrealloc(x,64); assert y is not None and a.usable_size(y)>=64
def test_realloc_shrink_same():
 a=D.Allocator(128); x=a.dlmalloc(32); assert a.dlrealloc(x,8)==x
def test_usable():
 a=D.Allocator(128); x=a.dlmalloc(10); assert a.usable_size(x)==16
def test_stats():
 a=D.Allocator(128); a.dlmalloc(16); s=a.stats(); assert s["allocated"]==16 and s["free"]==112
def test_coalesce():
 a=D.Allocator(64); x=a.dlmalloc(16); y=a.dlmalloc(16); a.dlfree(x); a.dlfree(y); assert a.stats()["largest_free"]==64 and a.stats()["blocks"]==1
def test_split_blocks():
 a=D.Allocator(64); a.dlmalloc(16); assert a.blocks()[0]==(0,16,True)
