import jemallocfield as J
def test_size_classes():
 assert J.size_class(1)==8 and J.size_class(8)==8 and J.size_class(9)==16 and J.size_class(33)==48 and J.size_class(100)==112 and J.size_class(4097)==8192
def test_size_class_invalid():
 try: J.size_class(0); assert False
 except ValueError: pass
def test_malloc_free():
 j=J.Jemalloc(); h=j.malloc(24); assert j.allocation_size(h)==32 and j.free(h) and not j.free(h)
def test_calloc():
 j=J.Jemalloc(); h=j.calloc(4,8); assert j.allocation_size(h)==32
def test_arena_round_robin():
 j=J.Jemalloc(2); a=j.malloc(8); b=j.malloc(8); c=j.malloc(8); assert (j.arena_of(a),j.arena_of(b),j.arena_of(c))==(0,1,0)
def test_explicit_arena_and_range():
 j=J.Jemalloc(2); h=j.malloc(8,arena=1); assert j.arena_of(h)==1
 try: j.malloc(8,arena=2); assert False
 except ValueError: pass
def test_realloc():
 j=J.Jemalloc(); h=j.malloc(8); assert j.realloc(h,100)==h and j.allocation_size(h)==112 and j.realloc(999,8) is None
def test_stats():
 j=J.Jemalloc(2); j.malloc(16); j.malloc(16,arena=1); s=j.stats()
 assert s["allocated"]==32 and s["active"]==32 and s["live_allocations"]==2 and s["per_arena"]=={0:16,1:16}
def test_mallctl():
 j=J.Jemalloc(4); j.malloc(8)
 assert j.mallctl("arenas.narenas")==4 and j.mallctl("stats.allocated")==8 and j.mallctl("version")=="5.4.0"
 try: j.mallctl("nope"); assert False
 except KeyError: pass
def test_size_classes_list(): assert J.size_classes()[:4]==[8,16,32,48] and J.VERSION=="5.4.0"
def test_free_updates_stats():
 j=J.Jemalloc(); h=j.malloc(64); j.free(h); assert j.stats()["allocated"]==0
