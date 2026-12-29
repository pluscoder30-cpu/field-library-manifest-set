import mpifield as M
def rt(n=4): return M.Runtime(n)
def test_size_and_rank_check():
 r=rt(); assert r.size==4 and r.comm_rank_check(0) and r.comm_rank_check(3) and not r.comm_rank_check(4)
def test_send_recv_order_and_status():
 r=rt(); r.send(0,1,"a",tag=7); r.send(0,1,"b",tag=7)
 d,st=r.recv(1,src=0,tag=7); assert d=="a" and st.source==0 and st.tag==7
 d2,_=r.recv(1); assert d2=="b"
def test_recv_no_match():
 r=rt(); d,st=r.recv(2,src=1); assert d is None and st is None
def test_any_source_tag():
 r=rt(); r.send(3,0,42,tag=9); d,st=r.recv(0); assert d==42 and st.source==3
def test_isend_irecv_wait():
 r=rt(); req=r.isend(0,2,"x"); assert req.wait()=="x"
 d,st=r.irecv(2,src=0).wait(); assert d=="x"
def test_sendrecv(): assert rt().sendrecv("fromA","fromB")==("fromB","fromA")
def test_bcast(): assert rt().bcast([10,20,30,40],root=2)==30
def test_reduce_allreduce():
 r=rt(); assert r.reduce([1.,2.,3.,4.],"sum")==10.0 and r.allreduce([1.,2.,3.],"max")==3.0 and r.allreduce([1.,2.,3.],"min")==1.0 and r.allreduce([2.,3.,4.],"prod")==24.0
def test_gather_scatter_allgather():
 r=rt(); assert r.gather(["a","b"])==["a","b"] and r.scatter([7,8,9])==[7,8,9] and r.allgather([1,2])==[1,2]
def test_alltoall_transpose(): assert rt(2).alltoall([[1,2],[3,4]])==[[1,3],[2,4]]
def test_barrier():
 r=rt(); assert r.barrier()==M.SUCCESS and r.barrier_count()==1
def test_constants(): assert M.COMM_WORLD=="MPI_COMM_WORLD" and M.ANY_SOURCE==-1
