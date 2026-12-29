import syclfield as S
def test_platform_devices():
    ps=S.get_platforms(); assert len(ps)==1 and ps[0].name=="AdaptiveCpp"
    ds=ps[0].get_devices(); assert [d.name for d in ds]==["field-cpu","field-gpu"]
    assert ds[0].is_cpu() and ds[1].is_gpu() and not ds[0].is_gpu()
def test_device_defaults():
    d=S.Device(); assert d.name=="field-cpu" and d.is_cpu() and not d.is_accelerator() and not d.is_host()
def test_context_devices():
    d=S.Device("dev-x","gpu"); c=S.Context(d); assert c.get_devices()==[d]
def test_queue_device():
    q=S.Queue(); assert q.get_device().is_cpu() and q.wait() is True
    q2=S.Queue(context=S.Context(S.Device("g","gpu"))); assert q2.get_device().is_gpu()
def test_buffer_basics():
    b=S.Buffer([1.0,2.0,3.0]); assert b.size()==3 and b.get(1)==2.0
    b.set(1,5.0); assert b.to_list()==[1.0,5.0,3.0]
def test_buffer_fill():
    b=S.Buffer([0,0,0,0]); b.fill(7); assert b.to_list()==[7,7,7,7]
def test_parallel_for_1d():
    b=S.Buffer([0.0]*6)
    ev=S.Queue().submit(lambda h: h.parallel_for(6, lambda i: b.set(i, float(i*i))))
    assert ev.wait() is True and b.to_list()==[0.0,1.0,4.0,9.0,16.0,25.0]
def test_parallel_for_2d():
    seen=[]; S.Queue().submit(lambda h: h.parallel_for((2,3), lambda i,j: seen.append(i*3+j)))
    assert seen==[0,1,2,3,4,5]
def test_single_task():
    out=[]; S.Queue().submit(lambda h: h.single_task(lambda: out.append("ran")))
    assert out==["ran"]
def test_kernel_reads_buffer():
    a=S.Buffer([1,2,3]); b=S.Buffer([0,0,0])
    S.Queue().submit(lambda h: h.parallel_for(3, lambda i: b.set(i, a.get(i)*10)))
    assert b.to_list()==[10,20,30]
