import gogcfield as G
def test_alloc_accounting():
 r=G.RuntimeGC(); a=r.alloc("a",16); assert r.mem_stats()["HeapAlloc"]==16 and r.heap_objects()==1
def test_alloc_align():
 r=G.RuntimeGC(); r.alloc("a",9); assert r.mem_stats()["HeapAlloc"]==16
def test_run_gc_collects_unrooted():
 r=G.RuntimeGC(); a=r.alloc("a",16); r.alloc("b",16); r.add_root(a); assert r.run_gc()==[2] and r.mem_stats()["HeapAlloc"]==16
def test_num_gc_and_pause():
 r=G.RuntimeGC(); r.run_gc(); r.run_gc(); s=r.mem_stats(); assert s["NumGC"]==2 and s["PauseTotalNs"]==2
def test_gc_percent():
 r=G.RuntimeGC(); assert r.set_gc_percent(50)==50; r.alloc("a",100); assert r.mem_stats()["NextGC"]==156
def test_next_gc_default():
 r=G.RuntimeGC(); r.alloc("a",64); assert r.mem_stats()["NextGC"]==128
def test_transitive_reach():
 r=G.RuntimeGC(); a=r.alloc("a",8); b=r.alloc("b",8,refs=[a]); r.add_root(b); assert r.reachable()==[a,b] and r.run_gc()==[]
def test_total_freed():
 r=G.RuntimeGC(); r.alloc("a",24); r.run_gc(); assert r.mem_stats()["TotalFreed"]==24
def test_remove_root_collect():
 r=G.RuntimeGC(); a=r.alloc("a",8); r.add_root(a); r.remove_root(a); assert r.run_gc()==[a]
def test_live_after_gc():
 r=G.RuntimeGC(); a=r.alloc("a",8); r.alloc("b",8); r.add_root(a); r.run_gc(); assert r.live()==[a]
