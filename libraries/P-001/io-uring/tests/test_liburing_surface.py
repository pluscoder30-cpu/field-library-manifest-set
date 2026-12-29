
import uringfield as u

def drain(ring):
    out = []
    while ring.cq_ready():
        cqe = ring.wait_cqe(); out.append((cqe.user_data, cqe.res)); ring.cqe_seen(cqe)
    return out

def test_ring_setup_pow2():
    r = u.queue_init(5)
    assert r.sq_capacity == 8 and r.cq_capacity == 16
    assert u.queue_init(8).sq_capacity == 8

def test_nop_completion():
    r = u.queue_init(8); sqe = r.get_sqe(); sqe.prep_nop(); sqe.set_data(7)
    assert r.submit() == 1
    assert drain(r) == [(7, 0)]

def test_read_write_results():
    r = u.queue_init(8)
    s1 = r.get_sqe(); s1.prep_read(3, 4096, 0); s1.set_data(1)
    s2 = r.get_sqe(); s2.prep_write(4, b"hello field", 128); s2.set_data(2)
    assert r.submit() == 2
    assert drain(r) == [(1, 4096), (2, 11)]

def test_accept_allocates_fds_in_order():
    r = u.queue_init(8)
    for i in range(2):
        s = r.get_sqe(); s.prep_accept(9); s.set_data(i)
    r.submit()
    assert drain(r) == [(0, 100), (1, 101)]

def test_timeout_result():
    r = u.queue_init(8); s = r.get_sqe(); s.prep_timeout(250); s.set_data(9)
    r.submit()
    assert drain(r) == [(9, u.ETIME)]

def test_sq_full_returns_none():
    r = u.queue_init(2)
    assert r.get_sqe() is not None and r.get_sqe() is not None
    assert r.get_sqe() is None
    assert r.sq_ready() == 2

def test_peek_does_not_consume():
    r = u.queue_init(4); s = r.get_sqe(); s.prep_nop(); s.set_data(3); r.submit()
    assert r.peek_cqe().user_data == 3 and r.cq_ready() == 1
    cqe = r.wait_cqe(); r.cqe_seen(cqe); assert r.cq_ready() == 0

def test_completion_order_is_submission_order():
    r = u.queue_init(16)
    for i in range(5):
        s = r.get_sqe(); s.prep_nop(); s.set_data(i)
    r.submit()
    assert [d for d, _ in drain(r)] == [0, 1, 2, 3, 4]
