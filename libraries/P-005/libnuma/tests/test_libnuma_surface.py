import numafield as N
def mk(): return N.Topology([2, 4], [1024, 2048])
def test_available(): assert mk().available() == 0
def test_nodes(): t = mk(); assert t.num_nodes() == 2 and t.max_node() == 1
def test_cpus(): t = mk(); assert t.num_cpus() == 6 and t.node_cpus(0) == [0, 1] and t.node_cpus(1) == [2, 3, 4, 5]
def test_memory(): t = mk(); assert t.node_memory(0) == 1024 and t.node_size(1) == 2048
def test_distance(): t = mk(); assert t.distance(0, 0) == 10 and t.distance(0, 1) == 20
def test_custom_distance():
    t = N.Topology([1, 1], [512, 512], distances=[[10, 21], [21, 10]]); assert t.distance(1, 0) == 21
def test_preferred():
    t = mk(); assert t.get_preferred() is None; t.set_preferred(1); assert t.get_preferred() == 1
def test_interleave():
    t = mk(); t.set_interleave([1, 0]); assert t.get_interleave() == [1, 0]
def test_alloc_on_node():
    t = mk(); assert t.allocate_on_node(100, 0) == (0, 0); assert t.allocate_on_node(50, 0) == (0, 100)
def test_alloc_exceeds_node():
    t = mk(); assert t.allocate_on_node(3000, 1) is None
def test_alloc_interleave_round_robin():
    t = mk(); t.set_interleave([0, 1])
    assert t.allocate_interleave(10)[0] == 0; assert t.allocate_interleave(10)[0] == 1; assert t.allocate_interleave(10)[0] == 0
def test_alloc_local_preferred():
    t = mk(); t.set_preferred(1); assert t.allocate_local(10) == (1, 0)
def test_stats_and_free_all():
    t = mk(); t.allocate_on_node(64, 0)
    assert t.node_stats(0)["allocated"] == 64 and t.stats()[1]["allocated"] == 0
    t.free_all(); assert t.node_stats(0)["allocated"] == 0
