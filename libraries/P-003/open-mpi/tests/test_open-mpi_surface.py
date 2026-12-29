import openmpifield as mpi
def test_init_finalize():
    mpi.Init(); assert mpi.Initialized(); mpi.Finalize(); assert not mpi.Initialized()
def test_world_and_comm():
    w=mpi.make_world(4)
    assert w.size()==4 and w.rank(2).Get_rank()==2 and w.rank(2).Get_size()==4
    assert w.comm_world().Get_rank()==0
def test_world_rejects_zero():
    try:
        mpi.make_world(0); assert False
    except ValueError: pass
def test_send_recv_point_to_point():
    w=mpi.make_world(2)
    w.rank(0).Send(42.5, dest=1, tag=7)
    val, st=w.rank(1).Recv(source=0, tag=7)
    assert val==42.5 and st.source==0 and st.tag==7
def test_send_recv_any_and_order():
    w=mpi.make_world(3)
    w.rank(2).Send("a", dest=0, tag=1); w.rank(1).Send("b", dest=0, tag=2)
    v1,_=w.rank(0).Recv(source=mpi.ANY_SOURCE, tag=2); v2,_=w.rank(0).Recv()
    assert v1=="b" and v2=="a"
def test_recv_no_message_raises():
    w=mpi.make_world(1)
    try:
        w.rank(0).Recv(); assert False
    except LookupError: pass
def test_send_recv_list_payload():
    w=mpi.make_world(2)
    w.rank(1).Send([1.0,2.0,3.0], dest=0, tag=0)
    val,_=w.rank(0).Recv(source=1); assert val==[1.0,2.0,3.0]
def test_barrier_and_bcast():
    w=mpi.make_world(3); c=w.rank(1)
    assert c.Barrier() is True and c.Bcast(9.0, root=0)==9.0 and mpi.collective_bcast([1.0,2.0], root=2)==[1.0,2.0]
def test_collective_reduce_scalars():
    assert mpi.collective_reduce([1.0,2.0,3.0,4.0], op=mpi.SUM)==10.0
    assert mpi.collective_reduce([3.0,1.0,2.0], op=mpi.MIN)==1.0
    assert mpi.collective_reduce([3.0,1.0,2.0], op=mpi.MAX)==3.0
    assert mpi.collective_reduce([2.0,3.0,4.0], op=mpi.PROD)==24.0
def test_collective_reduce_lists():
    assert mpi.collective_reduce([[1.0,10.0],[2.0,20.0],[3.0,30.0]], op=mpi.SUM)==[6.0,60.0]
def test_gather_scatter():
    assert mpi.collective_gather([10.0,20.0,30.0])==[10.0,20.0,30.0]
    assert mpi.collective_scatter([10.0,20.0,30.0], 3)==[10.0,20.0,30.0]
    w=mpi.make_world(3)
    assert w.rank(0).Gather(5.0, root=0)==[5.0,5.0,5.0] and w.rank(1).Gather(5.0, root=0) is None
    assert w.rank(2).Allgather(7.0)==[7.0,7.0,7.0]
    assert w.rank(1).Scatter([100.0,200.0,300.0], root=0)==200.0
def test_alltoall_and_self_reduce():
    w=mpi.make_world(2); c=w.rank(0)
    assert c.Alltoall([1.0,2.0])==[1.0,2.0] and c.Reduce(4.0, op=mpi.SUM, root=0)==4.0 and c.Allreduce(4.0)==4.0
