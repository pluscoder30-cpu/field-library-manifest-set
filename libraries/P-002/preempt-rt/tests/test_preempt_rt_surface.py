import rtfield as r

def test_rt_priority_range():
    assert r.valid_rt_prio(1) and r.valid_rt_prio(99)
    assert not r.valid_rt_prio(0) and not r.valid_rt_prio(100)
    s = r.new_system()
    try:
        s.create_task("bad", 100); assert False
    except ValueError: pass

def test_fifo_pick_highest_prio_then_arrival():
    s = r.new_system()
    s.create_task("low", 10); s.create_task("hi", 80); s.create_task("hi2", 80)
    assert s.schedule_pick() == "hi"
    s.set_runnable("hi", False); assert s.schedule_pick() == "hi2"

def test_rr_quantum_rotation():
    s = r.new_system()
    s.create_task("a", 50, "RR"); s.create_task("b", 50, "RR")
    picks = [s.tick() for _ in range(4)]
    assert picks == ["a", "a", "a", "b"]
    assert s.tasks["a"].runtime == 3 and s.tasks["b"].runtime == 1

def test_rtmutex_acquire_release_and_waiter_handoff():
    s = r.new_system()
    s.create_task("owner", 10); s.create_task("waiter", 20)
    s.new_mutex("m")
    assert s.mutex_acquire("m", "owner") == "acquired"
    assert s.mutex_acquire("m", "waiter") == "waiting"
    assert s.mutex_owner("m") == "owner" and s.mutex_has_waiters("m")
    assert s.mutex_release("m", "owner") == "waiter"
    assert s.mutex_owner("m") == "waiter"
    assert s.mutex_release("m", "waiter") is None and s.mutex_owner("m") is None

def test_rtmutex_deadlock_and_perm_errors():
    s = r.new_system()
    s.create_task("o", 10); s.create_task("x", 10); s.new_mutex("m")
    assert s.mutex_acquire("m", "o") == "acquired"
    assert s.mutex_acquire("m", "o") == "EDEADLK"
    assert s.mutex_release("m", "x") == "EPERM"

def test_waiter_order_priority_then_fifo():
    s = r.new_system()
    s.create_task("owner", 5)
    s.create_task("w_low", 30); s.create_task("w_hi", 70); s.create_task("w_hi2", 70)
    s.new_mutex("m"); s.mutex_acquire("m", "owner")
    for w in ("w_low", "w_hi", "w_hi2"): assert s.mutex_acquire("m", w) == "waiting"
    assert s.mutex_waiters("m") == ["w_hi", "w_hi2", "w_low"]

def test_priority_inheritance_boost_and_removal():
    s = r.new_system()
    s.create_task("low", 10); s.create_task("high", 90); s.new_mutex("m")
    s.mutex_acquire("m", "low"); s.mutex_acquire("m", "high")
    assert s.effective_prio("low") == 90
    assert s.schedule_pick() == "low"  # boosted owner runs ahead of the blocked high task's peers
    s.mutex_release("m", "low")
    assert s.effective_prio("high") == 90 and s.tasks["low"].base_prio == 10

def test_pi_boost_propagates_through_blocked_owner():
    s = r.new_system()
    s.create_task("a", 10); s.create_task("b", 20); s.create_task("c", 95)
    s.new_mutex("m1"); s.new_mutex("m2")
    s.mutex_acquire("m1", "a")            # a owns m1
    s.mutex_acquire("m2", "b")            # b owns m2
    assert s.mutex_acquire("m1", "b") == "waiting"   # b blocks on a
    assert s.mutex_acquire("m2", "c") == "waiting"   # c blocks on b
    assert s.effective_prio("b") == 95
    assert s.effective_prio("a") == 95    # boost propagated through b to a

def test_threaded_irq_bookkeeping():
    s = r.new_system()
    info = s.register_irq("eth0")
    assert info["prio"] == 50 and info["policy"] == "FIFO" and info["thread_state"] == "sleeping"
    assert s.raise_irq("eth0") == 1; assert s.raise_irq("eth0") == 2
    assert s.irq_info("eth0")["thread_state"] == "runnable"
    assert s.run_irq_thread("eth0") == 2
    info = s.irq_info("eth0")
    assert info["pending"] == 0 and info["handled"] == 2 and info["thread_state"] == "sleeping"

def test_wakeup_latency_accounting():
    s = r.new_system()
    assert s.record_wakeup("t", 100, 112) == 12
    assert s.record_wakeup("t", 200, 205) == 5
    assert s.latency_stats() == {"count": 2, "last": 5, "max": 12, "total": 17}
    assert s.wakeup_deadline_exceeded(10) is True
    assert s.wakeup_deadline_exceeded(20) is False

def test_blocked_task_not_picked():
    s = r.new_system()
    s.create_task("o", 10); s.create_task("w", 99); s.new_mutex("m")
    s.mutex_acquire("m", "o"); s.mutex_acquire("m", "w")
    assert s.schedule_pick() == "o"
