import pytest
from pthreadfield import (PthreadRuntime, MutexAttr, ThreadAttr, OnceControl,
                          WouldBlock, PTHREAD_CANCELED, EBUSY, EINVAL, ESRCH,
                          EDEADLK, EPERM, ETIMEDOUT, EAGAIN)

def rt(): return PthreadRuntime()
def two(r):
    _, a = r.create(); _, b = r.create(); return a, b

def test_create_and_join_returns_value():
    r = rt(); rc, t = r.create(lambda arg: arg * 2, 21)
    assert rc == 0 and r.run(t) == 0
    assert r.join(t) == (0, 42)

def test_main_thread_and_equal():
    r = rt(); assert r.self_tid() == 1 and r.equal(1, 1) == 1 and r.equal(1, 2) == 0

def test_join_before_exit_eagain_and_unknown_esrch():
    r = rt(); _, t = r.create(lambda a: 1)
    assert r.join(t)[0] == EAGAIN and r.join(999)[0] == ESRCH

def test_join_self_deadlk():
    r = rt(); assert r.join(1, caller=1)[0] == EDEADLK

def test_detached_auto_reap_and_join_einval():
    r = rt(); at = ThreadAttr(); assert at.setdetachstate(1) == 0
    _, t = r.create(lambda a: "x", attr=at); r.run(t)
    assert r.thread_state(t) == "reaped" and r.join(t)[0] == EINVAL

def test_detach_after_exit_reaps():
    r = rt(); _, t = r.create(lambda a: 7); r.run(t)
    assert r.detach(t) == 0 and r.thread_state(t) == "reaped" and r.detach(t) == EINVAL

def test_thread_exit_value():
    r = rt()
    def body(a): r.exit_thread(0, "bye")
    _, t = r.create(body); r.run(t); assert r.join(t) == (0, "bye")

def test_mutex_basic_and_trylock_ebusy():
    r = rt(); a, b = two(r); m = r.mutex_init()
    assert r.mutex_lock(a, m) == 0 and r.mutex_owner(m) == a
    assert r.mutex_trylock(b, m) == EBUSY
    assert r.mutex_unlock(a, m) == 0 and r.mutex_trylock(b, m) == 0

def test_mutex_errorcheck_deadlk_and_unlock_eperm():
    r = rt(); a, b = two(r); at = MutexAttr(); assert at.settype(1) == 0 and at.gettype() == (0, 1)
    m = r.mutex_init(at); assert r.mutex_lock(a, m) == 0
    assert r.mutex_lock(a, m) == EDEADLK and r.mutex_unlock(b, m) == EPERM

def test_mutex_recursive_counts():
    r = rt(); a, _ = two(r); at = MutexAttr(); at.settype(2); m = r.mutex_init(at)
    assert r.mutex_lock(a, m) == 0 and r.mutex_lock(a, m) == 0 and r.mutex_lock(a, m) == 0
    assert r.mutex_unlock(a, m) == 0 and r.mutex_owner(m) == a
    assert r.mutex_unlock(a, m) == 0 and r.mutex_unlock(a, m) == 0 and r.mutex_owner(m) is None

def test_mutex_blocked_waiter_handoff_fifo():
    r = rt(); a, b = two(r); _, c = r.create(); m = r.mutex_init()
    r.mutex_lock(a, m)
    with pytest.raises(WouldBlock): r.mutex_lock(b, m)
    with pytest.raises(WouldBlock): r.mutex_lock(c, m)
    assert r.mutex_waiters(m) == [b, c] and r.thread_state(b) == "blocked"
    r.mutex_unlock(a, m)
    assert r.mutex_owner(m) == b and r.thread_state(b) == "runnable"
    r.mutex_unlock(b, m); assert r.mutex_owner(m) == c

def test_mutex_timedlock_timeout_and_free():
    r = rt(); a, b = two(r); m = r.mutex_init()
    assert r.mutex_timedlock(a, m, 5) == 0; assert r.mutex_timedlock(b, m, 5) == ETIMEDOUT

def test_mutexattr_bad_type_einval():
    at = MutexAttr(); assert at.settype(9) == EINVAL

def test_cond_wait_signal_reacquires():
    r = rt(); a, b = two(r); m = r.mutex_init(); c = r.cond_init()
    r.mutex_lock(a, m)
    with pytest.raises(WouldBlock): r.cond_wait(a, c, m)
    assert r.mutex_owner(m) is None and r.cond_waiters(c) == [a] and r.thread_state(a) == "waiting"
    assert r.cond_signal(c) == 0
    assert r.mutex_owner(m) == a and r.thread_state(a) == "runnable" and r.threads[a]["cond_result"] == 0

def test_cond_wait_without_mutex_eperm_and_timedwait():
    r = rt(); a, _ = two(r); m = r.mutex_init(); c = r.cond_init()
    assert r.cond_wait(a, c, m) == EPERM
    r.mutex_lock(a, m); assert r.cond_timedwait(a, c, m, 3) == ETIMEDOUT

def test_cond_broadcast_wakes_all_in_order():
    r = rt(); a, b = two(r); m = r.mutex_init(); c = r.cond_init()
    r.mutex_lock(a, m)
    with pytest.raises(WouldBlock): r.cond_wait(a, c, m)
    r.mutex_lock(b, m)
    with pytest.raises(WouldBlock): r.cond_wait(b, c, m)
    assert r.cond_waiters(c) == [a, b]
    r.cond_broadcast(c)
    # first waiter reacquired; second queued on the mutex in order
    assert r.mutex_owner(m) == a and r.mutex_waiters(m) == [b]
    r.mutex_unlock(a, m); assert r.mutex_owner(m) == b

def test_rwlock_readers_share_writer_excluded():
    r = rt(); a, b = two(r); rw = r.rwlock_init()
    assert r.rwlock_rdlock(a, rw) == 0 and r.rwlock_rdlock(b, rw) == 0
    assert r.rwlock_trywrlock(a, rw) == EBUSY
    assert r.rwlock_unlock(a, rw) == 0 and r.rwlock_unlock(b, rw) == 0
    assert r.rwlock_trywrlock(a, rw) == 0 and r.rwlock_tryrdlock(b, rw) == EBUSY

def test_rwlock_writer_handoff():
    r = rt(); a, b = two(r); rw = r.rwlock_init()
    r.rwlock_rdlock(a, rw)
    with pytest.raises(WouldBlock): r.rwlock_wrlock(b, rw)
    r.rwlock_unlock(a, rw); assert rw.writer == b and r.thread_state(b) == "runnable"

def test_tsd_keys_and_destructor_on_exit():
    r = rt(); seen = []
    rc, k = r.key_create(seen.append); assert rc == 0
    _, t = r.create(lambda a: None)
    assert r.setspecific(t, k, "data") == 0 and r.getspecific(t, k) == "data"
    assert r.setspecific(t, 999, "x") == EINVAL
    r.run(t); assert seen == ["data"]
    assert r.key_delete(k) == 0 and r.key_delete(k) == EINVAL

def test_once_runs_once():
    r = rt(); ctl = OnceControl(); calls = []
    assert r.once(ctl, lambda: calls.append(1)) == 0 and r.once(ctl, lambda: calls.append(2)) == 0
    assert calls == [1] and ctl.runs == 1

def test_cancel_deferred_at_checkpoint():
    r = rt()
    def body(a):
        r.checkpoint(t); return "survived"
    _, t = r.create(body)
    assert r.cancel(t) == 0 and r.run(t) == 0
    assert r.thread_state(t) == "canceled" and r.join(t) == (0, PTHREAD_CANCELED)

def test_cancel_disabled_survives_and_async_immediate():
    r = rt(); _, t = r.create(lambda a: "ok")
    rc, old = r.setcancelstate(t, 1); assert (rc, old) == (0, 0)
    r.cancel(t); r.run(t); assert r.join(t) == (0, "ok")
    _, u = r.create(lambda a: "never")
    r.setcanceltype(u, 1); r.cancel(u); assert r.thread_state(u) == "canceled"

def test_cancel_unknown_esrch():
    r = rt(); assert r.cancel(999) == ESRCH
