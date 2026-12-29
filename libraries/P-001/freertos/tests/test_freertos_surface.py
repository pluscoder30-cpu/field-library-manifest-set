import freertosfield as fr

def test_priority_scheduling_order():
    k = fr.Kernel(); order = []
    def low(k, t):
        order.append("low"); yield None; order.append("low2")
    def high(k, t):
        order.append("high"); yield None; order.append("high2")
    k.create_task(low, "low", 1); k.create_task(high, "high", 5)
    k.start_scheduler()
    assert order == ["high", "high2", "low", "low2"]

def test_preemption_on_wake():
    k = fr.Kernel(); order = []
    def low(k, t):
        for i in range(6):
            order.append(f"low{i}"); yield None
    def high(k, t):
        yield fr.delay(3); order.append("high")
    k.create_task(low, "low", 1); k.create_task(high, "high", 9)
    k.start_scheduler()
    assert order.index("high") < order.index("low5")
    assert order[-1] == "low5"

def test_round_robin_equal_priority():
    k = fr.Kernel(); order = []
    def make(nm):
        def t(k, t):
            for i in range(3):
                order.append(nm); yield None
        return t
    k.create_task(make("a"), "a", 3); k.create_task(make("b"), "b", 3)
    k.start_scheduler()
    assert order == ["a", "b", "a", "b", "a", "b"]

def test_task_delay_and_tick():
    k = fr.Kernel(); seen = []
    def t(k, t):
        seen.append(k.tick_count); yield fr.delay(5); seen.append(k.tick_count)
    k.create_task(t, "t", 2); k.start_scheduler()
    assert seen[1] - seen[0] >= 5

def test_queue_send_receive_fifo():
    k = fr.Kernel(); got = []
    q = k.queue_create(4)
    def prod(k, t):
        for v in [10, 20, 30]:
            r = yield fr.queue_send(q, v, timeout=10); assert r == fr.pdPASS
    def cons(k, t):
        for _ in range(3):
            v = yield fr.queue_receive(q, timeout=10); got.append(v)
    k.create_task(prod, "prod", 3); k.create_task(cons, "cons", 2)
    k.start_scheduler()
    assert got == [10, 20, 30]

def test_queue_blocking_receive_wakes_on_send():
    k = fr.Kernel(); got = []
    q = k.queue_create(2)
    def cons(k, t):
        v = yield fr.queue_receive(q, timeout=50); got.append(v)
    def prod(k, t):
        yield fr.delay(4); yield fr.queue_send(q, 77, timeout=10)
    k.create_task(cons, "cons", 5); k.create_task(prod, "prod", 1)
    k.start_scheduler()
    assert got == [77]

def test_semaphores_binary_and_counting():
    k = fr.Kernel(); log = []
    b = k.binary_semaphore_create()
    c = k.counting_semaphore_create(2, 2)
    def t(k, t):
        r = yield fr.sem_take(b, timeout=0); log.append(("bin-empty", r))
        yield fr.sem_give(b)
        r = yield fr.sem_take(b, timeout=0); log.append(("bin-full", r))
        r1 = yield fr.sem_take(c, timeout=0); r2 = yield fr.sem_take(c, timeout=0)
        r3 = yield fr.sem_take(c, timeout=0); log.append(("count", r1, r2, r3))
    k.create_task(t, "t", 2); k.start_scheduler()
    assert log == [("bin-empty", fr.pdFALSE), ("bin-full", fr.pdTRUE), ("count", 1, 1, 0)]

def test_mutex_exclusion_order():
    k = fr.Kernel(); order = []
    m = k.mutex_create()
    def make(nm, prio):
        def t(k, t):
            yield fr.mutex_take(m, timeout=50)
            order.append(nm + "-in"); yield None; order.append(nm + "-out")
            yield fr.mutex_give(m)
        return t
    k.create_task(make("a", 4), "a", 4); k.create_task(make("b", 4), "b", 4)
    k.start_scheduler()
    assert order == ["a-in", "a-out", "b-in", "b-out"]

def test_event_group_wait_all_and_any():
    k = fr.Kernel(); log = []
    eg = k.event_group_create()
    def waiter(k, t):
        bits = yield fr.wait_bits(eg, 0b101, clear_on_exit=True, wait_all=True, timeout=50)
        log.append(bits)
    def setter(k, t):
        yield fr.set_bits(eg, 0b001); yield fr.delay(2); yield fr.set_bits(eg, 0b100)
    k.create_task(waiter, "w", 3); k.create_task(setter, "s", 2)
    k.start_scheduler()
    assert log == [0b101]
    assert eg.get_bits() == 0

def test_timer_oneshot_and_reload():
    k = fr.Kernel(); hits = []
    t1 = k.timer_create("once", 5, False, lambda tm: hits.append(("once", k.tick_count)))
    t2 = k.timer_create("reload", 3, True, lambda tm: hits.append(("reload", k.tick_count)))
    t1.start(); t2.start()
    k.advance_ticks(9)
    assert ("once", 5) in hits
    assert [h for h in hits if h[0] == "reload"] == [("reload", 3), ("reload", 6), ("reload", 9)]
    t2.stop(); k.advance_ticks(6)
    assert [h for h in hits if h[0] == "reload"] == [("reload", 3), ("reload", 6), ("reload", 9)]

def test_timer_fires_during_scheduler():
    k = fr.Kernel(); hits = []
    tm = k.timer_create("t", 4, False, lambda t: hits.append(k.tick_count)); tm.start()
    def task(k, t):
        yield fr.delay(10)
    k.create_task(task, "task", 1); k.start_scheduler()
    assert hits == [4]
