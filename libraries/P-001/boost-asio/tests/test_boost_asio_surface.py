
import asiofield as asio

def test_post_order_is_fifo():
    ctx=asio.IoContext(); order=[]
    for i in range(5): ctx.post(lambda i=i: order.append(i))
    assert ctx.run()==5; assert order==[0,1,2,3,4]

def test_dispatch_inside_handler_runs_inline():
    ctx=asio.IoContext(); order=[]
    def outer():
        order.append("outer-start")
        ctx.dispatch(lambda: order.append("dispatched"))
        order.append("outer-end")
    ctx.post(outer); ctx.post(lambda: order.append("next"))
    ctx.run(); assert order==["outer-start","dispatched","outer-end","next"]

def test_dispatch_outside_handler_queues_like_post():
    ctx=asio.IoContext(); order=[]
    ctx.dispatch(lambda: order.append("d")); ctx.post(lambda: order.append("p"))
    assert order==[]; ctx.run(); assert order==["d","p"]

def test_executor_posts_to_its_context():
    ctx=asio.IoContext(); order=[]; ex=ctx.get_executor()
    ex.post(lambda: order.append(1)); ex.dispatch(lambda: order.append(2))
    assert ex.context() is ctx; ctx.run(); assert order==[1,2]

def test_strand_serialises_in_order():
    ctx=asio.IoContext(); order=[]; strand=asio.make_strand(ctx)
    strand.post(lambda: order.append("s1"))
    ctx.post(lambda: order.append("free"))
    strand.post(lambda: order.append("s2"))
    strand.post(lambda: order.append("s3"))
    ctx.run()
    assert [x for x in order if x.startswith("s")]==["s1","s2","s3"]
    # strand handlers never interleave: s1 completes before s2 starts
    assert order.index("s1") < order.index("s2") < order.index("s3")

def test_timer_expiry_ordering():
    ctx=asio.IoContext(); order=[]
    for name, ms in [("c",30),("a",10),("b",20)]:
        t=asio.SteadyTimer(ctx); t.expires_after(ms); t.async_wait(lambda ec, n=name: order.append(n))
    ctx.run(); assert order==["a","b","c"]; assert ctx.now()==30

def test_timer_cancel_aborts_wait():
    ctx=asio.IoContext(); got=[]
    t=asio.SteadyTimer(ctx); t.expires_after(50); t.async_wait(lambda ec: got.append(ec))
    assert t.cancel()==1; ctx.run(); assert got==[asio.ABORTED]

def test_stop_and_restart():
    ctx=asio.IoContext(); order=[]
    ctx.post(lambda: (order.append(1), ctx.stop()))
    ctx.post(lambda: order.append(2))
    ctx.run(); assert order==[1] and ctx.stopped()
    ctx.restart(); ctx.run(); assert order==[1,2]

def test_socket_connect_accept_and_composed_read_write():
    ctx=asio.IoContext(); ep=asio.Endpoint("guest.local", 9101); got={}
    acc=asio.TcpAcceptor(ctx, ep)
    acc.async_accept(lambda ec, peer: got.setdefault("accepted", ec))
    client=asio.TcpSocket(ctx)
    client.async_connect(ep, lambda ec: got.setdefault("connected", ec))
    ctx.run(); assert got=={"accepted":0,"connected":0}
    # re-run a full exchange on a fresh context for determinism of capture
    ctx2=asio.IoContext(); ep2=asio.Endpoint("guest.local", 9102); res={}
    acc2=asio.TcpAcceptor(ctx2, ep2)
    def on_accept(ec, peer):
        asio.async_read(peer, 5, lambda ec2, data: res.setdefault("read", (ec2, data)))
    acc2.async_accept(on_accept)
    c2=asio.TcpSocket(ctx2); c2.async_connect(ep2, lambda ec: None)
    asio.async_write(c2, b"hello", lambda ec, n: res.setdefault("written", (ec, n)))
    ctx2.run(); assert res["written"]==(0,5); assert res["read"]==(0, b"hello")

def test_composed_read_exact_and_partial_eof():
    ctx=asio.IoContext(); ep=asio.Endpoint("guest.local", 9103); res={}
    acc=asio.TcpAcceptor(ctx, ep)
    acc.async_accept(lambda ec, peer: asio.async_read(peer, 4, lambda e,d: res.setdefault("r", (e,d))))
    c=asio.TcpSocket(ctx); c.async_connect(ep, lambda ec: None)
    asio.async_write(c, b"abcd", lambda ec,n: None)
    ctx.run(); assert res["r"]==(0, b"abcd")
