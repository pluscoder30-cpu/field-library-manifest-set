import cachelibfield as C
def test_put_get():
 c=C.Cache(3); assert c.put("a",1) is True; assert c.get("a")==1
def test_miss_default():
 c=C.Cache(2); assert c.get("x") is None and c.get("x",9)==9
def test_lru_eviction():
 c=C.Cache(2); c.put("a",1); c.put("b",2); c.get("a"); c.put("c",3); assert c.contains("b") is False and c.keys_lru()==["a","c"]
def test_stats():
 c=C.Cache(3); c.put("a",1); c.get("a"); c.get("z"); assert c.stats()=={"hits":1,"misses":1,"evictions":0,"size":1}
def test_overwrite():
 c=C.Cache(2); c.put("a",1); c.put("a",5); assert c.get("a")==5 and c.size()==1
def test_ttl_expiry():
 c=C.Cache(4,ttl=2); c.put("a",1); assert c.get("a")==1; assert c.get("a") is None
def test_peek_no_recency():
 c=C.Cache(2); c.put("a",1); c.put("b",2); assert c.peek("a")==1; c.put("c",3); assert c.contains("a") is False
def test_remove_clear():
 c=C.Cache(3); c.put("a",1); assert c.remove("a") is True and c.remove("a") is False; c.put("b",2); c.clear(); assert c.size()==0
def test_capacity_one():
 c=C.Cache(1); c.put("a",1); c.put("b",2); assert c.size()==1 and c.get("b")==2
def test_eviction_count():
 c=C.Cache(2); c.put("a",1); c.put("b",2); c.put("c",3); assert c.stats()["evictions"]==1
