
from crossbeam import Backoff, CachePadded, AtomicCell, ArrayQueue, SegQueue, WaitGroup, ShardedLock, umbrella_surface, SUBCRATE_REMAINDER
def test_umbrella_reexports_named():
    s=umbrella_surface(); assert "ArrayQueue" in s["crossbeam_queue"] and "Backoff" in s["crossbeam_utils"] and "channel" in s["crossbeam_channel"]
def test_remainder_named():
    assert SUBCRATE_REMAINDER==["channel","deque","epoch","queue","utils"]
def test_backoff_grows():
    b=Backoff(); vals=[b.snooze() for _ in range(3)]; assert vals==sorted(vals) and b.step==3; b.reset(); assert b.step==0
def test_cache_padded():
    c=CachePadded(7); assert c.value==7 and c.padding>0
def test_atomic_cell():
    a=AtomicCell(1); assert a.swap(2)==1 and a.load()==2
    assert a.compare_exchange(2,3)==(True,2) and a.compare_exchange(9,4)==(False,3)
def test_array_queue_bounded():
    q=ArrayQueue(2); assert q.push("a") is None and q.push("b") is None and q.push("c")=="c" and q.is_full()
    assert q.pop()=="a" and q.len()==1
def test_seg_queue():
    q=SegQueue(); q.push(1); q.push(2); assert q.pop()==1 and q.pop()==2 and q.pop() is None and q.is_empty()
def test_wait_group():
    w=WaitGroup(); w.add(2); assert not w.is_done(); w.done(); w.done(); assert w.is_done() and w.count()==0
def test_sharded_lock():
    s=ShardedLock("x"); assert s.read()=="x"; s.write("y"); assert s.read()=="y"
def test_scope_runs():
    from crossbeam import scope
    assert scope(lambda h: h["scoped"]) is True
