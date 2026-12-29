import openjdkcollectorsfield as G
def test_collectors_list(): assert G.COLLECTORS==["G1","ZGC","Shenandoah","Parallel","Serial","Epsilon"]
def test_unknown_collector():
 try: G.GCHeap("Nope"); assert False
 except ValueError: pass
def test_alloc_root_collect_keeps():
 h=G.GCHeap("G1"); a=h.allocate(); h.add_root(a); r=h.collect(); assert r["reclaimed"]==0 and r["live"]==1
def test_unrooted_reclaimed():
 h=G.GCHeap("Serial"); h.allocate(); h.allocate(); r=h.collect(); assert r["reclaimed"]==2 and r["live"]==0
def test_reference_chain():
 h=G.GCHeap("Parallel"); a=h.allocate(); b=h.allocate(); h.add_root(a); h.add_reference(a,b); assert h.collect()["live"]==2
def test_epsilon_never_collects():
 h=G.GCHeap("Epsilon"); h.allocate(); assert h.collect()["reclaimed"]==0 and h.stats()["live"]==1
def test_promote():
 h=G.GCHeap("G1"); a=h.allocate(); h.promote(a); assert h.generation_of(a)=="old"
def test_bad_generation():
 h=G.GCHeap("G1")
 try: h.allocate(generation="perm"); assert False
 except ValueError: pass
def test_remove_root():
 h=G.GCHeap("ZGC"); a=h.allocate(); h.add_root(a); h.remove_root(a); assert h.collect()["reclaimed"]==1
def test_capacity():
 h=G.GCHeap("Shenandoah",capacity=1); h.allocate()
 try: h.allocate(); assert False
 except MemoryError: pass
def test_stats():
 h=G.GCHeap("G1",capacity=10); h.allocate(); s=h.stats(); assert s["live"]==1 and s["collector"]=="G1"
def test_collections_count():
 h=G.GCHeap("G1"); h.collect(); h.collect(); assert h.stats()["collections"]==2
