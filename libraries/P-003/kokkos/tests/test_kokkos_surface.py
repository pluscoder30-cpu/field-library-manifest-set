import kokkosfield as kk
def test_view_basics():
    v=kk.View("a",4,3)
    assert v.rank==2 and v.extent(0)==4 and v.extent(1)==3 and v.size()==12 and v.label=="a"
    assert v(0,0)==0.0; v.set((1,2),7.5); assert v(1,2)==7.5
def test_view_fill_and_1d():
    v=kk.View("b",(5,)); v.fill(2.0); assert v.to_list()==[2.0]*5 and v(4)==2.0
def test_parallel_for_range():
    v=kk.View("c",10); kk.parallel_for(kk.RangePolicy(10), lambda i: v.set((i,), float(i*i)))
    assert v.to_list()==[float(i*i) for i in range(10)]
def test_parallel_for_offset_range():
    seen=[]; kk.parallel_for(kk.RangePolicy(3,7), lambda i: seen.append(i)); assert seen==[3,4,5,6]
def test_mdrange():
    v=kk.View("d",3,4); kk.parallel_for(kk.MDRangePolicy((3,4)), lambda i,j: v.set((i,j), float(i*10+j)))
    assert v(2,3)==23.0 and v(0,1)==1.0
def test_reduce_sum_min_max_prod():
    assert kk.parallel_reduce(10, lambda i: float(i))==45.0
    assert kk.parallel_reduce(kk.RangePolicy(1,6), lambda i: float(i), op="min")==1.0
    assert kk.parallel_reduce(kk.RangePolicy(1,6), lambda i: float(i), op="max")==5.0
    assert kk.parallel_reduce(4, lambda i: float(i+1), op="prod")==24.0
def test_scan():
    assert kk.parallel_scan(5, lambda i: float(i+1))==[1.0,3.0,6.0,10.0,15.0]
def test_deep_copy_view_and_scalar():
    a=kk.View("e",3); a.fill(4.0); b=kk.View("f",3); kk.deep_copy(b,a); assert b.to_list()==[4.0]*3
    kk.deep_copy(b, 9.0); assert b.to_list()==[9.0]*3
def test_mirror_view_is_copy():
    a=kk.View("g",2); a.set((0,),1.0); m=kk.create_mirror_view(a); m.set((0,),5.0)
    assert a(0)==1.0 and m(0)==5.0 and m.label=="g"
def test_init_fence():
    kk.initialize(); assert kk.is_initialized() and kk.fence() is True; kk.finalize(); assert not kk.is_initialized()
def test_reduce_mdrange():
    assert kk.parallel_reduce(kk.MDRangePolicy((2,3)), lambda i,j: 1.0)==6.0
