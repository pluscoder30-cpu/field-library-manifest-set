import pytest, ucxfield as U
def _pair():
    w=U.Context({"TLS":"all"}).create_worker()
    a=w.create_endpoint("a"); b=w.create_endpoint("b")
    a.connect("b"); b.connect("a"); return w,a,b
def test_version_and_config():
    assert U.version()=="1.19.0"
    c=U.Context({"TLS":"all"}); assert c.config()=={"TLS":"all"} and U.Context().config()=={}
def test_endpoint_address():
    w,a,b=_pair(); assert a.address=="ucx://ep:a" and a.name=="a" and not a.closed
def test_tag_send_recv_list():
    w,a,b=_pair(); req=a.tag_send([1,2,3],tag=7)
    assert req.test() is True and req.wait() is True
    assert b.pending(7)==1 and b.tag_recv(7)==[1,2,3] and b.pending(7)==0
def test_tag_send_recv_bytes():
    w,a,b=_pair(); a.tag_send(b"phi",tag=1); assert b.tag_recv(1)==b"phi"
def test_per_tag_fifo():
    w,a,b=_pair()
    a.tag_send([1],tag=1); a.tag_send([2],tag=2); a.tag_send([3],tag=1)
    assert b.tag_recv(2)==[2] and b.tag_recv(1)==[1] and b.tag_recv(1)==[3]
def test_recv_would_block():
    w,a,b=_pair()
    with pytest.raises(U.WouldBlock): b.tag_recv(99)
def test_bidirectional():
    w,a,b=_pair(); a.tag_send([10],tag=0); b.tag_send([20],tag=0)
    assert b.tag_recv(0)==[10] and a.tag_recv(0)==[20]
def test_listener():
    w=U.Context().create_worker(); l=w.create_listener(13337)
    assert l.port==13337 and l.address=="ucx://listener:13337" and w.flush() is True
def test_unconnected_send_raises():
    w=U.Context().create_worker(); a=w.create_endpoint("solo")
    with pytest.raises(RuntimeError): a.tag_send([1])
def test_close():
    w,a,b=_pair(); a.close(); assert a.closed is True
    with pytest.raises(RuntimeError): a.tag_send([1],tag=0)
    assert a.flush() is True
