import caffeinefield as F
def test_put_get():
 c=F.BoundedCache(3); c.put("a",1); assert c.get("a")==1
def test_miss():
 c=F.BoundedCache(2); assert c.get("x") is None and c.stats()["misses"]==1
def test_bound_evicts_least_frequent():
 c=F.BoundedCache(2); c.put("a",1); c.put("b",2); c.get("a"); c.get("a"); c.put("c",3); assert c.get_if_present("b") is None and c.get_if_present("a")==1
def test_expire_after_access():
 c=F.BoundedCache(4,expire_after_access=2); c.put("a",1); assert c.get("a")==1; c.clean_up(); c.clean_up(); assert c.get_if_present("a") is None
def test_invalidate():
 c=F.BoundedCache(3); c.put("a",1); assert c.invalidate("a") is True and c.invalidate("a") is False
def test_invalidate_all():
 c=F.BoundedCache(3); c.put("a",1); c.put("b",2); c.invalidate_all(); assert c.estimated_size()==0
def test_overwrite():
 c=F.BoundedCache(2); c.put("a",1); c.put("a",9); assert c.get("a")==9 and c.estimated_size()==1
def test_stats():
 c=F.BoundedCache(3); c.put("a",1); c.get("a"); c.get("z"); assert c.stats()=={"hits":1,"misses":1,"evictions":0,"size":1}
def test_as_dict():
 c=F.BoundedCache(3); c.put("a",1); c.put("b",2); assert c.as_dict()=={"a":1,"b":2}
def test_get_if_present_no_stats():
 c=F.BoundedCache(2); c.put("a",1); assert c.get_if_present("a")==1 and c.stats()["hits"]==0
