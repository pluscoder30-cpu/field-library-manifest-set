
import uvfield as uv

def test_timer_fires_in_due_order():
    loop = uv.default_loop(); order = []
    t1 = loop.timer(); t1.start(lambda h: order.append("late"), 50)
    t2 = loop.timer(); t2.start(lambda h: order.append("early"), 10)
    t3 = loop.timer(); t3.start(lambda h: order.append("mid"), 30)
    assert loop.run() == 0
    assert order == ["early", "mid", "late"]
    assert loop.now() == 50

def test_repeating_timer_and_stop():
    loop = uv.default_loop(); hits = []
    t = loop.timer()
    def cb(h):
        hits.append(loop.now())
        if len(hits) == 3: h.stop()
    t.start(cb, 10, repeat=10)
    loop.run()
    assert hits == [10, 20, 30]

def test_idle_and_prepare_ordering():
    loop = uv.default_loop(); seq = []
    idle = loop.idle(); prep = loop.prepare()
    idle.start(lambda h: (seq.append("idle"), h.stop()))
    prep.start(lambda h: (seq.append("prepare"), h.stop()))
    t = loop.timer(); t.start(lambda h: seq.append("timer"), 5)
    loop.run()
    assert seq[0] == "timer" and seq[1] == "idle" and seq[2] == "prepare"

def test_async_send():
    loop = uv.default_loop(); got = []
    a = loop.async_handle(lambda h: got.append("async"))
    t = loop.timer(); t.start(lambda h: a.send(), 5)
    t2 = loop.timer(); t2.start(lambda h: None, 10)
    loop.run()
    assert got == ["async"]

def test_queue_work_completion_order():
    loop = uv.default_loop(); done = []
    for i in range(3):
        loop.queue_work(lambda i=i: i * 10, lambda req, st, i=i: done.append((i, st)))
    loop.run()
    assert done == [(0, 0), (1, 10), (2, 20)]

def test_loop_stop():
    loop = uv.default_loop(); hits = []
    t = loop.timer()
    def cb(h):
        hits.append(1); loop.stop()
    t.start(cb, 5, repeat=5)
    loop.run()
    assert hits == [1]

def test_fs_event_surface():
    loop = uv.default_loop(); ev = []
    f = loop.fs_event(); f.start("/watch/dir", 0, lambda h, p, e, s: ev.append((p, e)))
    loop.emit_fs_event("/watch/dir", uv.CHANGE)
    loop.emit_fs_event("/other", uv.RENAME)
    assert ev == [("/watch/dir", uv.CHANGE)]

def test_run_once_mode():
    loop = uv.default_loop(); hits = []
    t = loop.timer(); t.start(lambda h: hits.append(loop.now()), 7, repeat=7)
    assert loop.run(uv.UV_RUN_ONCE) == 1
    assert hits == [7]
    t.stop()
