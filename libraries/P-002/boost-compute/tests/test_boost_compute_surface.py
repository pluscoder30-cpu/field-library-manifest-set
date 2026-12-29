import computefield as bc

def _queue():
    dev=bc.Device("dev-a", "vendor-a", "gpu", 1024)
    ctx=bc.Context(dev)
    return bc.CommandQueue(ctx, dev), ctx, dev

def test_device_bookkeeping():
    d=bc.Device("dev-a", "vendor-a", "gpu", 2048)
    assert d.name()=="dev-a"; assert d.vendor()=="vendor-a"; assert d.type()=="gpu"
    assert d.global_memory_size()==2048
    assert bc.system.default_device()==bc.default_device()
    assert bc.system.devices()[0].name()=="compute-device"
    p=bc.system.platforms()[0]; assert p.devices()[0]==bc.default_device()

def test_context_bookkeeping():
    d1=bc.Device("d1"); d2=bc.Device("d2")
    ctx=bc.Context([d1, d2])
    assert ctx.get_device()==d1; assert ctx.get_devices()==[d1, d2]
    ctx1=bc.Context(d2); assert ctx1.get_devices()==[d2]
    assert bc.Context().get_device()==bc.default_device()

def test_vector_construction_and_access():
    q,ctx,_=_queue()
    v=bc.DeviceVector([1,2,3], ctx)
    assert v.size()==3; assert len(v)==3; assert not v.empty()
    assert v[0]==1; assert v.front()==1; assert v.back()==3
    assert v.to_list()==[1,2,3]; assert list(v)==[1,2,3]
    v[1]=20; assert v.to_list()==[1,20,3]
    sized=bc.DeviceVector(4, ctx); assert sized.to_list()==[0,0,0,0]
    assert bc.DeviceVector(ctx=ctx).empty()

def test_vector_mutation():
    v=bc.DeviceVector([1,2,3])
    v.push_back(4); assert v.to_list()==[1,2,3,4]
    assert v.pop_back()==4; v.insert(1, 9); assert v.to_list()==[1,9,2,3]
    assert v.erase(1)==9; v.resize(5, 7); assert v.to_list()==[1,2,3,7,7]
    v.resize(2); assert v.to_list()==[1,2]
    v.reserve(16); assert v.capacity()>=16
    w=bc.DeviceVector([8,8]); v.swap(w); assert v.to_list()==[8,8] and w.to_list()==[1,2]
    v.clear(); assert v.empty() and v.size()==0
    v.assign([5,6]); assert v==[5,6]; assert v.begin().idx==0 and v.end().idx==2

def test_copy_host_device_roundtrip():
    q,ctx,_=_queue()
    host=[3,1,4,1,5]
    dev=bc.DeviceVector(ctx=ctx)
    bc.copy(host, dev, q); assert dev.to_list()==host
    back=[0]*5; bc.copy(dev, back, q); assert back==host
    part=bc.DeviceVector(ctx=ctx); bc.copy_n(host, 3, part, q); assert part.to_list()==[3,1,4]
    assert q.log()==["copy","copy","copy_n"]

def test_fill_and_fill_n():
    q,ctx,_=_queue()
    v=bc.DeviceVector(4, ctx); bc.fill(v, 7, q); assert v.to_list()==[7,7,7,7]
    bc.fill_n(v, 2, 1, q); assert v.to_list()==[1,1,7,7]

def test_transform():
    q,ctx,_=_queue()
    src=bc.DeviceVector([1,2,3,4], ctx); dst=bc.DeviceVector(ctx=ctx)
    bc.transform(src, dst, lambda x: x*x, q); assert dst.to_list()==[1,4,9,16]
    assert src.to_list()==[1,2,3,4]

def test_reduce_and_accumulate():
    q,ctx,_=_queue()
    v=bc.DeviceVector([1,2,3,4], ctx)
    assert bc.reduce(v, q)==10
    assert bc.accumulate(v, 100, q)==110
    assert bc.accumulate(v, 1, q, op=lambda a,b: a*b)==24
    assert bc.reduce(bc.DeviceVector(ctx=ctx), q)==0

def test_sort_and_sort_by_key():
    q,ctx,_=_queue()
    v=bc.DeviceVector([5,2,8,1,9,3], ctx)
    assert not bc.is_sorted(v); bc.sort(v, q); assert v.to_list()==[1,2,3,5,8,9]
    assert bc.is_sorted(v)
    keys=bc.DeviceVector([3,1,2], ctx); vals=bc.DeviceVector(["c","a","b"], ctx)
    bc.sort_by_key(keys, vals, q); assert keys.to_list()==[1,2,3]; assert vals.to_list()==["a","b","c"]

def test_count_and_count_if():
    q,ctx,_=_queue()
    v=bc.DeviceVector([1,2,2,3,2,4], ctx)
    assert bc.count(v, 2, q)==3; assert bc.count(v, 9, q)==0
    assert bc.count_if(v, lambda x: x%2==0, q)==4

def test_reverse():
    q,ctx,_=_queue()
    v=bc.DeviceVector([1,2,3], ctx); bc.reverse(v, q); assert v.to_list()==[3,2,1]

def test_queue_bookkeeping_and_order():
    q,ctx,dev=_queue()
    assert q.context() is ctx; assert q.device()==dev
    order=[]
    e1=q.enqueue("first", lambda: order.append(1))
    e2=q.enqueue("second", lambda: order.append(2))
    assert order==[1,2]; assert e1.status()=="complete"; e2.wait()
    assert q.log()==["first","second"]; assert q.enqueued_count()==2
    q.flush(); assert q.finish()==2

def test_queue_orders_algorithm_calls():
    q,ctx,_=_queue()
    v=bc.DeviceVector([3,1,2], ctx)
    bc.sort(v, q); bc.fill_n(v, 1, 9, q); bc.reverse(v, q)
    assert q.log()==["sort","fill_n","reverse"]; assert q.finish()==3
    assert v.to_list()==[3,2,9]

def test_readme_example_shape():
    # The documented example's shape: default device, context, queue,
    # copy host -> device, sort on the device, copy back.
    gpu=bc.system.default_device()
    ctx=bc.Context(gpu); queue=bc.CommandQueue(ctx, gpu)
    host=[9,4,7,1]
    device_vector=bc.DeviceVector(ctx=ctx)
    bc.copy(host, device_vector, queue)
    bc.sort(device_vector, queue)
    bc.copy(device_vector, host, queue)
    assert host==[1,4,7,9]
