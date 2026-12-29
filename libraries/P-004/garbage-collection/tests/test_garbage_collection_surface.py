import gcfield as G
def test_alloc_ids():
 h=G.Heap(); assert h.allocate("a")==1 and h.allocate("b")==2
def test_root_reachable():
 h=G.Heap(); a=h.allocate("a"); h.add_root(a); assert h.reachable()==[a]
def test_collect_unreachable():
 h=G.Heap(); a=h.allocate("a"); b=h.allocate("b"); h.add_root(a); assert h.collect()==[b] and h.live()==[a]
def test_transitive():
 h=G.Heap(); a=h.allocate("a"); b=h.allocate("b",refs=[a]); c=h.allocate("c"); h.add_root(b); assert h.reachable()==[a,b] and h.collect()==[c]
def test_cycle_unrooted_collected():
 h=G.Heap(); a=h.allocate("a"); b=h.allocate("b",refs=[a]); h.set_refs(a,[b]); assert h.collect()==[a,b]
def test_cycle_rooted_kept():
 h=G.Heap(); a=h.allocate("a"); b=h.allocate("b",refs=[a]); h.set_refs(a,[b]); h.add_root(a); assert h.collect()==[] and h.live()==[a,b]
def test_remove_root():
 h=G.Heap(); a=h.allocate("a"); h.add_root(a); h.remove_root(a); assert h.collect()==[a]
def test_stats():
 h=G.Heap(); a=h.allocate("a"); h.allocate("b"); h.add_root(a); h.collect(); assert h.stats()=={"live":1,"collections":1,"collected_total":1,"roots":1}
def test_set_refs():
 h=G.Heap(); a=h.allocate("a"); b=h.allocate("b"); h.set_refs(a,[b]); assert h.refs(a)==[b]
def test_name():
 h=G.Heap(); a=h.allocate("root-obj"); assert h.name_of(a)=="root-obj"
def test_second_collect_empty():
 h=G.Heap(); h.allocate("x"); assert h.collect()==[1] and h.collect()==[]
