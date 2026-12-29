import hwlocfield as W
def topo(): return W.Topology()
def test_counts():
 t=topo(); assert t.count("Machine")==1 and t.count("NUMANode")==2 and t.count("Core")==4 and t.count("PU")==8
def test_depths():
 t=topo(); assert t.depth_of("Machine")==0 and t.depth_of("Core")==5 and t.depth_of("PU")==6
def test_get_obj():
 t=topo(); o=t.get_obj("Core",2); assert o["type"]=="Core" and o["os_index"]==2 and t.get_obj("Core",99) is None
def test_cpusets():
 t=topo(); assert t.whole_cpuset()=="0xff" and t.get_obj("PU",3)["cpuset"]=="0x08" and t.get_obj("NUMANode",1)["cpuset"]=="0xf0"
def test_memory():
 t=topo(); assert t.memory_of(0)==8388608 and t.total_memory_kb()==16777216 and t.memory_of(9) is None
def test_distances():
 t=topo(); assert t.distance(0,0)==10 and t.distance(0,1)==21 and t.distance(0,5) is None and t.distance_matrix()==[[10,21],[21,10]]
def test_cache_sizes():
 t=topo(); assert t.get_obj("L1Cache",0)["cache_kb"]==32 and t.get_obj("L3Cache",1)["cache_kb"]==16384
def test_is_in_cpuset():
 t=topo(); assert t.is_in_cpuset("NUMANode",0,3) and not t.is_in_cpuset("NUMANode",0,4) and t.is_in_cpuset("Core",1,3)
def test_types(): assert topo().types()[0]=="Machine" and "PU" in topo().types()
def test_custom_shape():
 t=W.Topology(numa_nodes=1,cores_per_node=1,threads_per_core=1); assert t.count("PU")==1 and t.whole_cpuset()=="0x01"
def test_version(): assert W.VERSION=="2.16.0"
