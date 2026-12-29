import pagereplacementfield as P
def test_policies(): assert P.POLICIES==["LRU","FIFO","Clock","LFU"]
def test_bad_policy():
 try: P.PolicyCache(2,"Nope"); assert False
 except ValueError: pass
def test_put_get():
 c=P.PolicyCache(2); c.put("a",1); assert c.get("a")==1 and c.get("x") is None
def test_lru_eviction():
 c=P.PolicyCache(2,"LRU"); c.put("a",1); c.put("b",2); c.get("a"); c.put("c",3); assert "b" not in c and "a" in c and "c" in c
def test_fifo_eviction():
 c=P.PolicyCache(2,"FIFO"); c.put("a",1); c.put("b",2); c.get("a"); c.put("c",3); assert "a" not in c and "b" in c
def test_clock_eviction():
 c=P.PolicyCache(2,"Clock"); c.put("a",1); c.put("b",2); c.put("c",3); assert len(c)==2 and c.stats()["evictions"]==1
def test_lfu_eviction():
 c=P.PolicyCache(2,"LFU"); c.put("a",1); c.put("b",2); c.get("a"); c.get("a"); c.put("c",3); assert "b" not in c
def test_update_no_evict():
 c=P.PolicyCache(1,"LRU"); c.put("a",1); c.put("a",9); assert c.get("a")==9 and c.stats()["evictions"]==0
def test_stats():
 c=P.PolicyCache(3); c.put("a",1); c.get("a"); c.get("z"); s=c.stats(); assert s["hits"]==1 and s["misses"]==1 and s["size"]==1
def test_simulate():
 r=P.simulate("LRU",2,[1,2,1,3]); assert r["faults"]==3 and r["hits"]==1
def test_simulate_all_hits_after_fill():
 r=P.simulate("FIFO",3,[1,2,3,1,2]); assert r["faults"]==3
def test_order():
 c=P.PolicyCache(3,"LRU"); c.put("a",1); c.put("b",2); c.get("a"); assert c.keys_in_order()==["b","a"]
