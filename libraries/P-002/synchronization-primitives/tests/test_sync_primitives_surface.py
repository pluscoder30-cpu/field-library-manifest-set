import pytest
from syncfield import (SyncRuntime, WouldBlock, EPERM, EAGAIN, EINVAL,
                       EBUSY, EDEADLK, ETIMEDOUT)

def rt(): return SyncRuntime()
def actors(r, n=3): return [r.new_actor() for _ in range(n)]

def test_mutex_basic_owner_and_trylock():
    r = rt(); a, b = actors(r, 2); m = r.mutex_init()
    assert r.mutex_lock(a, m) == 0 and r.mutex_owner(m) == a and r.mutex_locked(m)
    assert r.mutex_trylock(b, m) == EBUSY
    assert r.mutex_unlock(b, m) == EPERM
    assert r.mutex_unlock(a, m) == 0 and not r.mutex_locked(m)
    assert r.mutex_trylock(b, m) == 0 and r.mutex_owner(m) == b

def test_mutex_self_deadlk_and_recursive():
    r = rt(); a, = actors(r, 1); m = r.mutex_init()
    r.mutex_lock(a, m); assert r.mutex_lock(a, m) == EDEADLK
    m2 = r.mutex_init(recursive=True)
    assert r.mutex_lock(a, m2) == 0 and r.mutex_lock(a, m2) == 0
    assert r.mutex_unlock(a, m2) == 0 and r.mutex_owner(m2) == a
    assert r.mutex_unlock(a, m2) == 0 and r.mutex_owner(m2) is None

def test_mutex_handoff_fifo():
    r = rt(); a, b, c = actors(r); m = r.mutex_init(); r.mutex_lock(a, m)
    with pytest.raises(WouldBlock): r.mutex_lock(b, m)
    with pytest.raises(WouldBlock): r.mutex_lock(c, m)
    assert r.mutex_waiters(m) == [b, c] and r.actor_state(b) == "blocked"
    r.mutex_unlock(a, m)
    assert r.mutex_owner(m) == b and r.actor_state(b) == "runnable"
    r.mutex_unlock(b, m); assert r.mutex_owner(m) == c

def test_mutex_timedlock():
    r = rt(); a, b = actors(r, 2); m = r.mutex_init()
    assert r.mutex_timedlock(a, m, 5) == 0
    assert r.mutex_timedlock(b, m, 5) == ETIMEDOUT and r.mutex_timedlock(a, m, 5) == EDEADLK

def test_counting_semaphore_wait_post_bookkeeping():
    r = rt(); a, b = actors(r, 2); s = r.semaphore_init(2)
    assert r.sem_wait(a, s) == 0 and r.sem_value(s) == 1
    assert r.sem_wait(b, s) == 0 and r.sem_value(s) == 0
    assert r.sem_trywait(a, s) == EAGAIN
    assert r.sem_post(s) == 0 and r.sem_value(s) == 1
    assert r.sem_wait(a, s) == 0 and r.sem_value(s) == 0

def test_semaphore_blocked_waiter_handoff():
    r = rt(); a, b = actors(r, 2); s = r.semaphore_init(1)
    r.sem_wait(a, s)
    with pytest.raises(WouldBlock): r.sem_wait(b, s)
    assert r.sem_waiters(s) == [b] and r.actor_state(b) == "blocked"
    assert r.sem_post(s) == 0
    assert r.sem_value(s) == 0 and r.actor_state(b) == "runnable" and r.actors[b]["sem_result"] == 0

def test_semaphore_timedwait():
    r = rt(); a, = actors(r, 1); s = r.semaphore_init(0)
    assert r.sem_timedwait(a, s, 3) == ETIMEDOUT
    r.sem_post(s); assert r.sem_timedwait(a, s, 3) == 0

def test_binary_semaphore_caps_at_one():
    r = rt(); a, = actors(r, 1); s = r.binary_semaphore_init(1)
    assert r.sem_post(s) == EINVAL and r.sem_value(s) == 1
    assert r.sem_wait(a, s) == 0 and r.sem_value(s) == 0
    assert r.sem_post(s) == 0 and r.sem_value(s) == 1
    with pytest.raises(ValueError): r.binary_semaphore_init(2)

def test_cond_wait_signal_reacquires():
    r = rt(); a, = actors(r, 1); m = r.mutex_init(); c = r.cond_init()
    r.mutex_lock(a, m)
    with pytest.raises(WouldBlock): r.cond_wait(a, c, m)
    assert r.mutex_owner(m) is None and r.cond_waiters(c) == [a] and r.actor_state(a) == "waiting"
    assert r.cond_signal(c) == 0
    assert r.mutex_owner(m) == a and r.actor_state(a) == "runnable" and r.actors[a]["cond_result"] == 0

def test_cond_wait_requires_mutex_and_timedwait():
    r = rt(); a, = actors(r, 1); m = r.mutex_init(); c = r.cond_init()
    assert r.cond_wait(a, c, m) == EPERM and r.cond_timedwait(a, c, m, 3) == EPERM
    r.mutex_lock(a, m); assert r.cond_timedwait(a, c, m, 3) == ETIMEDOUT

def test_cond_broadcast_order_and_mutex_queue():
    r = rt(); a, b = actors(r, 2); m = r.mutex_init(); c = r.cond_init()
    r.mutex_lock(a, m)
    with pytest.raises(WouldBlock): r.cond_wait(a, c, m)
    r.mutex_lock(b, m)
    with pytest.raises(WouldBlock): r.cond_wait(b, c, m)
    assert r.cond_waiters(c) == [a, b]
    r.cond_broadcast(c)
    assert r.mutex_owner(m) == a and r.mutex_waiters(m) == [b]
    r.mutex_unlock(a, m); assert r.mutex_owner(m) == b

def test_barrier_generations_and_reuse():
    r = rt(); a, b, c = actors(r); bar = r.barrier_init(3)
    with pytest.raises(WouldBlock): r.barrier_wait(a, bar)
    with pytest.raises(WouldBlock): r.barrier_wait(b, bar)
    assert r.barrier_waiting(bar) == [a, b] and r.barrier_generation(bar) == 0
    assert r.barrier_wait(c, bar) == "leader"
    assert r.barrier_generation(bar) == 1 and r.barrier_last_released(bar) == [a, b, c]
    assert r.actor_state(a) == "runnable" and r.actors[a]["barrier_result"] == "released"
    with pytest.raises(WouldBlock): r.barrier_wait(a, bar)
    assert r.barrier_generation(bar) == 1 and r.barrier_waiting(bar) == [a]

def test_barrier_single_party_and_double_wait():
    r = rt(); a, b = actors(r, 2); bar = r.barrier_init(1)
    assert r.barrier_wait(a, bar) == "leader" and r.barrier_generation(bar) == 1
    bar2 = r.barrier_init(2)
    with pytest.raises(WouldBlock): r.barrier_wait(a, bar2)
    assert r.barrier_wait(a, bar2) == EINVAL
    assert r.barrier_wait(b, bar2) == "leader"
    with pytest.raises(ValueError): r.barrier_init(0)

def test_rwlock_writer_preference_readers_share():
    r = rt(); a, b = actors(r, 2); rw = r.rwlock_init()
    assert r.rwlock_rdlock(a, rw) == 0 and r.rwlock_rdlock(b, rw) == 0
    assert r.rw_readers(rw) == [a, b] and r.rwlock_trywrlock(a, rw) == EBUSY
    assert r.rwlock_unlock(a, rw) == 0 and r.rwlock_unlock(b, rw) == 0
    assert r.rwlock_trywrlock(a, rw) == 0 and r.rwlock_tryrdlock(b, rw) == EBUSY

def test_rwlock_writer_preference_blocks_new_readers():
    r = rt(); a, b, c = actors(r); rw = r.rwlock_init("writer")
    r.rwlock_rdlock(a, rw)
    with pytest.raises(WouldBlock): r.rwlock_wrlock(b, rw)
    with pytest.raises(WouldBlock): r.rwlock_rdlock(c, rw)
    assert r.rw_reader_waiters(rw) == [c]
    r.rwlock_unlock(a, rw)
    assert r.rw_writer(rw) == b and r.rw_readers(rw) == []
    r.rwlock_unlock(b, rw)
    assert r.rw_readers(rw) == [c] and r.actor_state(c) == "runnable"

def test_rwlock_reader_preference_admits_readers_first():
    r = rt(); a, b, c = actors(r); rw = r.rwlock_init("reader")
    r.rwlock_wrlock(a, rw)
    with pytest.raises(WouldBlock): r.rwlock_rdlock(b, rw)
    with pytest.raises(WouldBlock): r.rwlock_wrlock(c, rw)
    r.rwlock_unlock(a, rw)
    assert r.rw_readers(rw) == [b] and r.rw_writer(rw) is None
    r.rwlock_unlock(b, rw); assert r.rw_writer(rw) == c

def test_rwlock_self_write_deadlk_and_bad_unlock():
    r = rt(); a, b = actors(r, 2); rw = r.rwlock_init()
    r.rwlock_wrlock(a, rw)
    assert r.rwlock_wrlock(a, rw) == EDEADLK and r.rwlock_unlock(b, rw) == EINVAL
    with pytest.raises(ValueError): r.rwlock_init("bogus")

def test_spinlock_spins_in_the_open():
    r = rt(); a, b = actors(r, 2); s = r.spinlock_init()
    assert r.spin_lock(a, s) == 0 and r.spin_owner(s) == a
    assert r.spin_trylock(b, s) == EBUSY and r.spin_count(s) == 0
    with pytest.raises(WouldBlock): r.spin_lock(b, s)
    assert r.spin_count(s) == 1 and r.actor_state(b) == "runnable"
    assert r.spin_unlock(b, s) == EPERM
    assert r.spin_unlock(a, s) == 0 and r.spin_lock(b, s) == 0
    assert r.spin_lock(b, s) == EDEADLK

def test_futex_wait_wake_counts():
    r = rt(); a, b, c = actors(r); r.futex_set("addr1", 7)
    with pytest.raises(WouldBlock): r.futex_wait(a, "addr1", 7)
    with pytest.raises(WouldBlock): r.futex_wait(b, "addr1", 7)
    with pytest.raises(WouldBlock): r.futex_wait(c, "addr1", 7)
    assert r.futex_waiters("addr1") == [a, b, c]
    assert r.futex_wake("addr1", 2) == 2
    assert r.futex_waiters("addr1") == [c] and r.actor_state(a) == "runnable"
    assert r.futex_result(b) == 0 and r.futex_result(c) is None
    assert r.futex_wake_all("addr1") == 1 and r.futex_waiters("addr1") == []

def test_futex_mismatch_eagain_and_value_change():
    r = rt(); a, = actors(r, 1); r.futex_set("x", 1)
    assert r.futex_wait(a, "x", 2) == EAGAIN and r.futex_waiters("x") == []
    assert r.futex_get("unset") == 0
    r.futex_set("x", 5); assert r.futex_get("x") == 5
    assert r.futex_wake("nowhere", 3) == 0

def test_futex_wake_leaves_other_addresses():
    r = rt(); a, b = actors(r, 2); r.futex_set("p", 1); r.futex_set("q", 1)
    with pytest.raises(WouldBlock): r.futex_wait(a, "p", 1)
    with pytest.raises(WouldBlock): r.futex_wait(b, "q", 1)
    assert r.futex_wake("p", 1) == 1
    assert r.futex_waiters("q") == [b] and r.actor_state(b) == "waiting"
