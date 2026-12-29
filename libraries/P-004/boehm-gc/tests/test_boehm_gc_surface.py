import boehmgcfield as G
def test_allocate_get():
 h=G.Heap(); o=h.allocate("hello"); assert h.get(o)=="hello" and h.live_count()==1
def test_bytes():
 h=G.Heap(); h.allocate("a",16); h.allocate("b",32); assert h.bytes_allocated()==48
def test_allocate_atomic_and_malloc():
 h=G.Heap(); a=h.allocate_atomic("x"); b=h.malloc("y"); assert h.live_count()==2 and h.get(a)=="x" and h.get(b)=="y"
def test_collect_unrooted():
 h=G.Heap(); h.allocate("junk"); assert h.collect()==1 and h.live_count()==0
def test_root_survives():
 h=G.Heap(); o=h.allocate("keep"); h.add_root(o); assert h.collect()==0 and h.get(o)=="keep"
def test_transitive_refs_survive():
 h=G.Heap(); a=h.allocate("a"); b=h.allocate("b"); h.set_ref(a,b); h.add_root(a); assert h.collect()==0 and h.live_count()==2
def test_unreachable_chain_collected():
 h=G.Heap(); a=h.allocate("a"); b=h.allocate("b"); h.set_ref(a,b); assert h.collect()==2
def test_remove_root_then_collect():
 h=G.Heap(); o=h.allocate("x"); h.add_root(o); h.remove_root(o); assert h.collect()==1
def test_free():
 h=G.Heap(); o=h.allocate("x",24); h.free(o); assert h.live_count()==0 and h.bytes_allocated()==0
def test_reachable():
 h=G.Heap(); a=h.allocate("a"); b=h.allocate("b"); h.set_ref(a,b); h.add_root(a); assert h.reachable(b) and not h.reachable(999)
def test_collections_count():
 h=G.Heap(); h.collect(); h.collect(); assert h.collections()==2
def test_is_root():
 h=G.Heap(); o=h.allocate("x"); assert not h.is_root(o); h.add_root(o); assert h.is_root(o)
