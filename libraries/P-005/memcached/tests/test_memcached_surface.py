import memcachedfield as M
def test_set_get():
    c = M.Cache(); assert c.set("a", "hello") is True; assert c.get("a") == "hello"
def test_miss_default():
    c = M.Cache(); assert c.get("nope") is None and c.get("nope", "d") == "d"
def test_add_only_absent():
    c = M.Cache(); c.set("a", 1); assert c.add("a", 2) is False; assert c.add("b", 2) is True; assert c.get("a") == 1
def test_replace_only_present():
    c = M.Cache(); assert c.replace("x", 1) is False; c.set("x", 1); assert c.replace("x", 9) is True; assert c.get("x") == 9
def test_delete():
    c = M.Cache(); c.set("a", 1); assert c.delete("a") is True; assert c.delete("a") is False; assert c.get("a") is None
def test_incr_decr():
    c = M.Cache(); c.set("n", 10); assert c.incr("n") == 11; assert c.incr("n", 5) == 16
    assert c.decr("n", 20) == 0; assert c.incr("missing") is None
def test_expiry_ttl():
    c = M.Cache(); c.set("k", "v", ttl=3)
    assert c.get("k") == "v"; assert c.get("k") == "v"; assert c.get("k") is None
def test_touch_extends():
    c = M.Cache(); c.set("k", "v", ttl=3); c.get("k")
    assert c.touch("k", 10) is True; assert c.get("k") == "v"; assert c.touch("missing", 5) is False
def test_lru_eviction():
    c = M.Cache(max_items=2); c.set("a", 1); c.set("b", 2); c.get("a"); c.set("c", 3)
    assert c.get("b") is None and c.get("a") == 1 and c.get("c") == 3 and c.stats()["evictions"] == 1
def test_flush_all():
    c = M.Cache(); c.set("a", 1); assert c.flush_all() is True; assert c.stats()["curr_items"] == 0
def test_get_many():
    c = M.Cache(); c.set("a", 1); c.set("b", 2); assert c.get_many(["a", "b", "z"]) == {"a": 1, "b": 2}
def test_stats_counts():
    c = M.Cache(); c.set("a", 1); c.get("a"); c.get("zz")
    s = c.stats(); assert s["hits"] == 1 and s["misses"] == 1 and s["cmd_set"] == 1 and s["curr_items"] == 1 and s["total_items"] == 1
def test_overwrite_same_key():
    c = M.Cache(); c.set("a", "x"); c.set("a", "yy"); assert c.get("a") == "yy" and c.stats()["curr_items"] == 1
