import nuttxfield as nx

def test_priority_scheduling_order():
    k = nx.Kernel(); order = []
    def low(k, t):
        order.append("low"); yield None; order.append("low2")
    def high(k, t):
        order.append("high"); yield None; order.append("high2")
    k.task_create(low, "low", 10); k.task_create(high, "high", 200)
    k.start_scheduler()
    assert order == ["high", "high2", "low", "low2"]

def test_round_robin_equal_priority():
    k = nx.Kernel(); order = []
    def make(nm):
        def t(k, t):
            for i in range(3):
                order.append(nm); yield None
        return t
    k.task_create(make("a"), "a", 100); k.task_create(make("b"), "b", 100)
    k.start_scheduler()
    assert order == ["a", "b", "a", "b", "a", "b"]

def test_task_delay_and_tick():
    k = nx.Kernel(); seen = []
    def t(k, t):
        seen.append(k.tick_count); yield nx.delay(5); seen.append(k.tick_count)
    k.task_create(t, "t", 100); k.start_scheduler()
    assert seen[1] - seen[0] >= 5

def test_mq_priority_order():
    k = nx.Kernel(); got = []
    mq = k.mq_create(8)
    def prod(k, t):
        yield nx.mq_send(mq, "low", prio=1, timeout=10)
        yield nx.mq_send(mq, "urgent", prio=30, timeout=10)
        yield nx.mq_send(mq, "mid", prio=10, timeout=10)
        yield nx.mq_send(mq, "urgent2", prio=30, timeout=10)
    def cons(k, t):
        for _ in range(4):
            v = yield nx.mq_receive(mq, timeout=20); got.append(v)
    k.task_create(prod, "prod", 120); k.task_create(cons, "cons", 110)
    k.start_scheduler()
    assert got == ["urgent", "urgent2", "mid", "low"]

def test_mq_blocking_receive_wakes_on_send():
    k = nx.Kernel(); got = []
    mq = k.mq_create(4)
    def cons(k, t):
        v = yield nx.mq_receive(mq, timeout=50); got.append(v)
    def prod(k, t):
        yield nx.delay(3); yield nx.mq_send(mq, "hello", prio=5, timeout=10)
    k.task_create(cons, "cons", 150); k.task_create(prod, "prod", 90)
    k.start_scheduler()
    assert got == ["hello"]

def test_semaphore_wait_post():
    k = nx.Kernel(); log = []
    s = k.sem_create(0)
    def waiter(k, t):
        r = yield nx.sem_wait(s, timeout=50); log.append(("waited", r))
    def poster(k, t):
        yield nx.delay(2); yield nx.sem_post(s)
    k.task_create(waiter, "w", 130); k.task_create(poster, "p", 80)
    k.start_scheduler()
    assert log == [("waited", nx.OK)]
    assert s.value == 0

def test_mutex_exclusion_order():
    k = nx.Kernel(); order = []
    m = k.mutex_create()
    def make(nm):
        def t(k, t):
            yield nx.mutex_lock(m, timeout=50)
            order.append(nm + "-in"); yield None; order.append(nm + "-out")
            yield nx.mutex_unlock(m)
        return t
    k.task_create(make("a"), "a", 100); k.task_create(make("b"), "b", 100)
    k.start_scheduler()
    assert order == ["a-in", "a-out", "b-in", "b-out"]

def test_driver_register_open_read_write_ioctl():
    k = nx.Kernel()
    drv = nx.CharDriver("tty0", data=b"nuttx")
    assert k.register_driver("/dev/tty0", drv) == nx.OK
    assert k.register_driver("/dev/tty0", drv) == nx.ERROR
    h = k.open("/dev/tty0")
    assert h.read(3) == b"nut"
    assert h.write(b"!") == 1
    assert h.ioctl(0x100, 42) == nx.OK
    assert drv.ioctl_log == [(0x100, 42)]
    h2 = k.open("/dev/tty0")
    assert h2.read(10) == b"nuttx!"
    assert k.drivers.paths() == ["/dev/tty0"]
    assert k.unregister_driver("/dev/tty0") == nx.OK

def test_driver_open_unknown_path():
    k = nx.Kernel()
    try:
        k.open("/dev/nope"); assert False, "should have raised"
    except FileNotFoundError:
        pass

def test_watchdog_fires_and_cancel():
    k = nx.Kernel(); hits = []
    w1 = k.wdog_create(lambda w: hits.append(("w1", k.tick_count))); w1.start(5)
    w2 = k.wdog_create(lambda w: hits.append(("w2", k.tick_count))); w2.start(3); w2.cancel()
    k.advance_ticks(6)
    assert hits == [("w1", 5)]

def test_watchdog_fires_during_scheduler():
    k = nx.Kernel(); hits = []
    w = k.wdog_create(lambda wd: hits.append(k.tick_count)); w.start(4)
    def task(k, t):
        yield nx.delay(10)
    k.task_create(task, "task", 100); k.start_scheduler()
    assert hits == [4]
