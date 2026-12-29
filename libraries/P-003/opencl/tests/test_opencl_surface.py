import openclfield as cl
def _ctx():
    p=cl.get_platforms()[0]; d=cl.get_devices(p); return p,d,cl.Context(d)
def test_platforms_and_info():
    ps=cl.get_platforms(); assert len(ps)==1
    assert ps[0].info(cl.CL_PLATFORM_NAME)=="Field Platform" and ps[0].info(cl.CL_PLATFORM_VERSION)=="OpenCL 3.0"
def test_devices_and_filter():
    p=cl.get_platforms()[0]; all_d=cl.get_devices(p); assert len(all_d)==2
    gpu=cl.get_devices(p, cl.CL_DEVICE_TYPE_GPU); assert len(gpu)==1 and gpu[0].info(cl.CL_DEVICE_MAX_COMPUTE_UNITS)==64
    assert all_d[0].info(cl.CL_DEVICE_GLOBAL_MEM_SIZE)==17179869184
def test_context():
    p,d,ctx=_ctx(); assert ctx.device_count()==2 and ctx.info(cl.CL_CONTEXT_DEVICES)==d
def test_queue():
    p,d,ctx=_ctx(); q=cl.CommandQueue(ctx,d[0]); assert q.info(cl.CL_QUEUE_PROPERTIES)==0 and cl.finish(q)==cl.CL_SUCCESS
def test_buffer_from_data():
    p,d,ctx=_ctx(); b=cl.create_buffer(ctx, cl.CL_MEM_READ_WRITE|cl.CL_MEM_COPY_HOST_PTR, data=[1.0,2.0,3.0])
    assert b.size()==3 and b.to_list()==[1.0,2.0,3.0]
def test_buffer_sized_zeroed():
    p,d,ctx=_ctx(); b=cl.create_buffer(ctx, cl.CL_MEM_READ_WRITE, size=4); assert b.to_list()==[0.0]*4
def test_buffer_invalid():
    p,d,ctx=_ctx()
    try:
        cl.create_buffer(ctx, cl.CL_MEM_READ_WRITE); assert False
    except cl.CLError as e: assert e.code==cl.CL_INVALID_BUFFER_SIZE
def test_enqueue_write_read_offset():
    p,d,ctx=_ctx(); q=cl.CommandQueue(ctx,d[0]); b=cl.create_buffer(ctx, cl.CL_MEM_READ_WRITE, size=5)
    assert cl.enqueue_write_buffer(q,b,[9.0,8.0],offset=1)==0
    assert cl.enqueue_read_buffer(q,b)==[0.0,9.0,8.0,0.0,0.0] and cl.enqueue_read_buffer(q,b,count=2,offset=1)==[9.0,8.0]
def test_program_kernel_ndrange():
    p,d,ctx=_ctx(); q=cl.CommandQueue(ctx,d[1]); prog=cl.Program(ctx,"kernel void sq(global float* b){}")
    assert prog.build()==0
    b=cl.create_buffer(ctx, cl.CL_MEM_READ_WRITE, data=[1.0,2.0,3.0,4.0])
    def sq(gid, buf):
        vals=buf.to_list(); vals[gid]=vals[gid]*vals[gid]; cl.enqueue_write_buffer(q, buf, vals)
    k=prog.create_kernel("sq", sq); k.set_arg(0,b); assert k.args()==[b]
    assert cl.enqueue_nd_range_kernel(q,k,4)==0; assert b.to_list()==[1.0,4.0,9.0,16.0]
def test_error_codes():
    assert cl.CL_SUCCESS==0 and cl.CL_INVALID_VALUE==-30 and cl.CL_INVALID_BUFFER_SIZE==-61
def test_kernel_args_padding():
    p,d,ctx=_ctx(); prog=cl.Program(ctx,"x"); prog.build(); k=prog.create_kernel("k", lambda gid,a,b: None)
    k.set_arg(1, 42); assert k.args()==[None,42]
