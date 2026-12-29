import opencilkfield as oc
def test_spawn_sync_order():
    oc.cilk_spawn(lambda: 1); oc.cilk_spawn(lambda: 2); assert oc.pending_count()==2
    assert oc.cilk_sync()==[1,2] and oc.pending_count()==0
def test_spawn_args_and_result():
    t=oc.cilk_spawn(lambda a,b: a+b, 3, 4); oc.cilk_sync(); assert t.result==7
def test_cilk_for():
    out=[]; oc.cilk_for(8, lambda i: out.append(i*i)); assert out==[i*i for i in range(8)]
def test_cilk_for_range():
    out=[]; oc.cilk_for_range(2,6, lambda i: out.append(i)); assert out==[2,3,4,5]
def test_cilk_for_grainsize_accepted():
    out=[]; oc.cilk_for(4, lambda i: out.append(i), grainsize=2); assert out==[0,1,2,3]
def test_reducer_sum_over_cilk_for():
    r=oc.ReducerSum(); oc.cilk_for(10, lambda i: r.add(float(i))); assert r.value==45.0
def test_reducer_min_max():
    mn=oc.ReducerMin(); mx=oc.ReducerMax()
    for v in [5.0,2.0,9.0,1.0]: mn.add(v); mx.add(v)
    assert mn.value==1.0 and mx.value==9.0
def test_reducer_list():
    r=oc.ReducerList(); oc.cilk_for(4, lambda i: r.append(i)); assert r.to_list()==[0,1,2,3] and r.value==[0,1,2,3]
def test_reducer_update():
    r=oc.ReducerSum(10.0); r.update(lambda v: v*2); assert r.value==20.0
def test_fib_fork_join():
    assert oc.fib(10)==55 and oc.fib(6)==8
def test_nested_spawn():
    def outer():
        oc.cilk_spawn(lambda: 10); return oc.cilk_sync()
    assert outer()==[10]
