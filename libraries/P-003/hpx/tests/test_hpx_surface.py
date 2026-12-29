import hpxfield as h
def test_async(): assert h.async_(lambda x: x*2, 21).get()==42
def test_future_valid(): assert h.async_(lambda: 1).valid() is True
def test_apply():
    seen=[]; h.apply(seen.append, 9); assert seen==[9]
def test_dataflow(): assert h.dataflow(lambda a,b: a+b, h.async_(lambda: 2), h.async_(lambda: 3)).get()==5
def test_threads(): assert h.get_num_threads()==4
def test_for_each(): assert h.for_each(lambda x: x+1,[1,2,3])==[2,3,4]
def test_transform(): assert h.transform(lambda x: x*x,[2,3])==[4,9]
def test_reduce(): assert h.reduce_([1,2,3,4])==10; assert h.reduce_([],5)==5
def test_sort(): assert h.parallel_sort([3,1,2])==[1,2,3]
