import pytest, triofield as T
def test_run_returns():
    fn=lambda x: x*3
    assert T.run(fn, 7)==21
def test_nursery_order_and_args():
    log=[]
    with T.open_nursery() as n:
        n.start_soon(lambda v: log.append(v), "a")
        n.start_soon(lambda v: log.append(v), "b")
    assert log==["a","b"] and n.started==["<lambda>","<lambda>"]
def test_nursery_exception_propagates():
    def boom(): raise ValueError("x")
    with pytest.raises(ValueError):
        with T.open_nursery() as n: n.start_soon(boom)
def test_cancel_scope_catches():
    with T.CancelScope() as scope:
        scope.cancel()
        T.check_cancelled()
    assert scope.cancelled_caught is True and scope.cancel_called is True
def test_cancelled_propagates_without_scope_cancel():
    with pytest.raises(T.Cancelled):
        with T.CancelScope() as scope:
            raise T.Cancelled()
    assert scope.cancelled_caught is False
def test_check_cancelled_quiet_when_not_cancelled():
    with T.CancelScope() as scope:
        T.check_cancelled()
    assert scope.cancelled_caught is False
def test_channel_roundtrip():
    s,r=T.create_memory_channel(2)
    s.send_nowait(10); s.send_nowait(20)
    assert r.receive_nowait()==10 and r.receive_nowait()==20
def test_channel_would_block_full():
    s,r=T.create_memory_channel(1); s.send_nowait(1)
    with pytest.raises(T.WouldBlock): s.send_nowait(2)
def test_channel_empty_would_block_and_closed():
    s,r=T.create_memory_channel(1)
    with pytest.raises(T.WouldBlock): r.receive_nowait()
    s.close()
    with pytest.raises(T.EndOfChannel): r.receive_nowait()
    with pytest.raises(T.EndOfChannel): s.send_nowait(1)
def test_channel_iteration_after_close():
    s,r=T.open_memory_channel(4)
    for v in [1,2,3]: s.send_nowait(v)
    s.close(); assert list(r)==[1,2,3]
def test_channel_in_nursery():
    s,r=T.create_memory_channel(3); got=[]
    def producer():
        for v in [5,6]: s.send_nowait(v)
        s.close()
    def consumer(): got.extend(list(r))
    with T.open_nursery() as n:
        n.start_soon(producer); n.start_soon(consumer)
    assert got==[5,6]
