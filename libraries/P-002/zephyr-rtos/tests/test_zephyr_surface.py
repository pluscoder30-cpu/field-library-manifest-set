import zephyrfield as z

def test_priority_order_coop_then_preempt():
    k = z.Kernel(); order = []
    def make(nm):
        def t(k, t):
            order.append(nm); yield None; order.append(nm + "2")
        return t
    k.thread_create(make("low"), "low", 10)
    k.thread_create(make("mid"), "mid", 0)
    k.thread_create(make("coop"), "coop", -5)
    k.start_scheduler()
    assert order == ["coop", "coop2", "mid", "mid2", "low", "low2"]

def test_preemption_on_wake():
    k = z.Kernel(); order = []
    def low(k, t):
        for i in range(6):
            order.append(f"low{i}"); yield None
    def high(k, t):
        yield z.sleep(3); order.append("high")
    k.thread_create(low, "low", 10); k.thread_create(high, "high", -1)
    k.start_scheduler()
    assert order.index("high") < order.index("low5")
    assert order[-1] == "low5"

def test_timeslicing_equal_priority():
    k = z.Kernel(); order = []
    k.sched_time_slice_set(2, 5)
    def make(nm):
        def t(k, t):
            for i in range(4):
                order.append(nm); yield None
        return t
    k.thread_create(make("a"), "a", 3); k.thread_create(make("b"), "b", 3)
    k.start_scheduler()
    assert order == ["a", "a", "b", "b", "a", "a", "b", "b"]

def test_no_timeslice_equal_priority_runs_on():
    k = z.Kernel(); order = []
    def make(nm):
        def t(k, t):
            for i in range(3):
                order.append(nm); yield None
        return t
    k.thread_create(make("a"), "a", 3); k.thread_create(make("b"), "b", 3)
    k.start_scheduler()
    assert order == ["a", "a", "a", "b", "b", "b"]

def test_sleep_and_uptime():
    k = z.Kernel(); seen = []
    def t(k, t):
        seen.append(k.uptime_get()); yield z.sleep(50); seen.append(k.uptime_get())
    k.thread_create(t, "t", 2); k.start_scheduler()
    assert seen[1] - seen[0] >= 50

def test_semaphore_counts_and_limit():
    k = z.Kernel(); log = []
    s = k.sem_init(0, 1)
    c = k.sem_init(2, 3)
    def t(k, t):
        r = yield z.sem_take(s, timeout=z.K_NO_WAIT); log.append(("empty", r))
        yield z.sem_give(s); log.append(("count", s.count_get()))
        yield z.sem_give(s); yield z.sem_give(s); log.append(("limited", s.count_get()))
        r = yield z.sem_take(s, timeout=z.K_NO_WAIT); log.append(("took", r))
        r1 = yield z.sem_take(c, timeout=z.K_NO_WAIT)
        r2 = yield z.sem_take(c, timeout=z.K_NO_WAIT)
        r3 = yield z.sem_take(c, timeout=z.K_NO_WAIT)
        log.append(("counting", r1, r2, r3))
    k.thread_create(t, "t", 2); k.start_scheduler()
    assert log == [("empty", -z.EAGAIN), ("count", 1), ("limited", 1),
                   ("took", 0), ("counting", 0, 0, -z.EAGAIN)]

def test_semaphore_blocking_take_wakes_on_give():
    k = z.Kernel(); log = []
    s = k.sem_init(0, 1)
    def cons(k, t):
        r = yield z.sem_take(s, timeout=50); log.append(("cons", r, k.uptime_get()))
    def prod(k, t):
        yield z.sleep(4); yield z.sem_give(s)
    k.thread_create(cons, "cons", 1); k.thread_create(prod, "prod", 5)
    k.start_scheduler()
    assert log[0][0] == "cons" and log[0][1] == 0 and log[0][2] >= 4

def test_mutex_exclusion_and_recursion():
    k = z.Kernel(); order = []; codes = []
    m = k.mutex_init()
    def rec(k, t):
        r1 = yield z.mutex_lock(m, timeout=z.K_NO_WAIT)
        r2 = yield z.mutex_lock(m, timeout=z.K_NO_WAIT)
        u1 = yield z.mutex_unlock(m); u2 = yield z.mutex_unlock(m)
        codes.extend([r1, r2, u1, u2])
    k.thread_create(rec, "rec", 1); k.start_scheduler()
    assert codes == [0, 0, 0, 0]
    m2 = k.mutex_init()
    def make(nm):
        def t(k, t):
            yield z.mutex_lock(m2, timeout=50)
            order.append(nm + "-in"); yield None; order.append(nm + "-out")
            yield z.mutex_unlock(m2)
        return t
    k.thread_create(make("a"), "a", 4); k.thread_create(make("b"), "b", 4)
    k.start_scheduler()
    assert order == ["a-in", "a-out", "b-in", "b-out"]

def test_msgq_fifo_counts_and_nowait_codes():
    k = z.Kernel(); got = []; codes = []
    q = k.msgq_init(4, 2)
    def prod(k, t):
        for v in [10, 20]:
            r = yield z.msgq_put(q, v, timeout=z.K_NO_WAIT); codes.append(r)
        r = yield z.msgq_put(q, 30, timeout=z.K_NO_WAIT); codes.append(("full", r))
        codes.append(("used", q.num_used()))
    def cons(k, t):
        yield z.sleep(10)
        for _ in range(2):
            v = yield z.msgq_get(q, timeout=10); got.append(v)
        v = yield z.msgq_get(q, timeout=z.K_NO_WAIT); codes.append(("empty", v))
    k.thread_create(prod, "prod", 3); k.thread_create(cons, "cons", 2)
    k.start_scheduler()
    assert got == [10, 20]
    assert codes == [0, 0, ("full", -z.ENOMSG), ("used", 2), ("empty", -z.ENOMSG)]

def test_msgq_blocking_get_wakes_on_put():
    k = z.Kernel(); got = []
    q = k.msgq_init(4, 2)
    def cons(k, t):
        v = yield z.msgq_get(q, timeout=50); got.append(v)
    def prod(k, t):
        yield z.sleep(4); yield z.msgq_put(q, 77, timeout=10)
    k.thread_create(cons, "cons", 1); k.thread_create(prod, "prod", 5)
    k.start_scheduler()
    assert got == [77]

def test_pipe_put_get_and_partial():
    k = z.Kernel(); log = []
    p = k.pipe_init(8)
    small = k.pipe_init(4)
    def t(k, t):
        n = yield z.pipe_put(p, b"hello", min_xfer=1, timeout=z.K_NO_WAIT)
        log.append(("put", n))
        data = yield z.pipe_get(p, 5, min_xfer=1, timeout=z.K_NO_WAIT)
        log.append(("get", data))
        n2 = yield z.pipe_put(small, b"abcdef", min_xfer=1, timeout=z.K_NO_WAIT)
        log.append(("partial", n2))
        d2 = yield z.pipe_get(small, 4, min_xfer=1, timeout=z.K_NO_WAIT)
        log.append(("small", d2))
    k.thread_create(t, "t", 2); k.start_scheduler()
    assert log == [("put", 5), ("get", b"hello"), ("partial", 4), ("small", b"abcd")]

def test_timer_oneshot_periodic_status():
    k = z.Kernel(); hits = []
    t1 = k.timer_init(lambda tm: hits.append(("once", k.uptime_get())))
    t2 = k.timer_init(lambda tm: hits.append(("reload", k.uptime_get())))
    t1.start(5, 0); t2.start(3, 3)
    k.advance_ticks(9)
    assert ("once", 5) in hits
    assert [h for h in hits if h[0] == "reload"] == [("reload", 3), ("reload", 6), ("reload", 9)]
    assert t2.status_get() == 3
    assert t2.status_get() == 0
    t2.stop(); k.advance_ticks(6)
    assert [h for h in hits if h[0] == "reload"] == [("reload", 3), ("reload", 6), ("reload", 9)]

def test_timer_fires_during_scheduler():
    k = z.Kernel(); hits = []
    tm = k.timer_init(lambda t: hits.append(k.uptime_get())); tm.start(4, 0)
    def task(k, t):
        yield z.sleep(10)
    k.thread_create(task, "task", 1); k.start_scheduler()
    assert hits == [4]

def test_work_queue_fifo_and_dedup():
    k = z.Kernel(); order = []
    wq = k.work_queue_start("wq", priority=5)
    w1 = k.work_init(lambda w: order.append("w1"))
    w2 = k.work_init(lambda w: order.append("w2"))
    w3 = k.work_init(lambda w: order.append("w3"))
    wq.submit(w1); wq.submit(w2); wq.submit(w1); wq.submit(w3)
    def task(k, t):
        yield z.sleep(2)
    k.thread_create(task, "task", 1); k.start_scheduler()
    assert order == ["w1", "w2", "w3"]

def test_mem_slab_alloc_free_counts():
    k = z.Kernel(); log = []
    s = k.mem_slab_init(16, 2)
    def t(k, t):
        b1 = yield z.slab_alloc(s, timeout=z.K_NO_WAIT)
        b2 = yield z.slab_alloc(s, timeout=z.K_NO_WAIT)
        log.append(("used", s.num_used(), s.num_free()))
        r = yield z.slab_alloc(s, timeout=z.K_NO_WAIT)
        log.append(("full", r))
        s.free(b1)
        b3 = yield z.slab_alloc(s, timeout=z.K_NO_WAIT)
        log.append(("reused", b3 is not None, s.num_used()))
    k.thread_create(t, "t", 2); k.start_scheduler()
    assert log == [("used", 2, 0), ("full", -z.ENOMEM), ("reused", True, 2)]

def test_heap_alloc_free():
    k = z.Kernel()
    h = k.heap_init(256)
    a = h.alloc(100)
    assert a is not None and len(a) == 100
    b = h.alloc(200)
    assert b is None
    h.free(a)
    c = h.alloc(200)
    assert c is not None and len(c) == 200
