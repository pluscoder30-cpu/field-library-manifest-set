import futharkfield as f
def test_array_model():
    a=f.make_array([1,2,3]); assert f.to_list(a)==[1,2,3]; assert f.length(a)==3; assert not f.is_empty(a); assert f.is_empty([])
    assert f.iota(5)==[0,1,2,3,4]; assert f.replicate(3,7)==[7,7,7]; assert f.tabulate(4, lambda i: i*i)==[0,1,4,9]
    assert f.head(a)==1; assert f.tail(a)==[2,3]; assert f.last(a)==3; assert f.take(2,a)==[1,2]; assert f.drop(1,a)==[2,3]; assert f.indices(a)==[0,1,2]
def test_shape_ops():
    assert f.reverse([1,2,3])==[3,2,1]; assert f.concat([1,2],[3])==[1,2,3]; assert f.flatten([[1,2],[3]])==[1,2,3]
    assert f.transpose([[1,2,3],[4,5,6]])==[[1,4],[2,5],[3,6]]; assert f.reshape((2,3),[1,2,3,4,5,6])==[[1,2,3],[4,5,6]]
    assert f.rotate(1,[1,2,3])==[2,3,1]; assert f.range_(1,6,2)==[1,3,5]
def test_map_zip():
    assert f.map_(lambda x: x*2,[1,2,3])==[2,4,6]; assert f.map2(lambda x,y: x+y,[1,2],[10,20])==[11,22]
    assert f.zip_([1,2],["a","b"])==[(1,"a"),(2,"b")]; assert f.unzip([(1,"a"),(2,"b")])==([1,2],["a","b"])
def test_reduce():
    assert f.reduce_(lambda a,b: a+b,0,[1,2,3,4])==10; assert f.reduce_(lambda a,b: a*b,1,[1,2,3,4])==24
    assert f.reduce_comm(lambda a,b: a+b,0,[5,5])==10; assert f.reduce_(lambda a,b: a+b,0,[])==0
def test_scan():
    assert f.scan(lambda a,b: a+b,0,[1,2,3,4])==[1,3,6,10]; assert f.scan(lambda a,b: a*b,1,[2,3,4])==[2,6,24]; assert f.scan(lambda a,b: a+b,0,[])==[]
def test_filter_partition():
    assert f.filter_(lambda x: x%2==0,[1,2,3,4,5,6])==[2,4,6]; assert f.filter_(lambda x: x>10,[1,2])==[]
    assert f.partition(lambda x: x%2==0,[1,2,3,4])==([2,4],[1,3])
def test_scatter():
    assert f.scatter([0,0,0,0],[0,2],[9,7])==[9,0,7,0]; assert f.scatter([1,1],[1],[5])==[1,5]
    assert f.scatter_add([0,0,0],[0,0,1],[1,2,3])==[3,3,0]
def test_histogram():
    assert f.histogram(3,[0,1,0,2,0],[1,1,1,1,1])==[3,1,1]; assert f.histogram(2,[0,0],[5,7])==[12,0]; assert f.histogram(4,[],[])==[0,0,0,0]
def test_sort():
    assert f.sort([3,1,2])==[1,2,3]; assert f.sort_by_key(lambda x: -x,[1,3,2])==[3,2,1]
def test_scalar_operators():
    assert f.add(2,3)==5; assert f.sub(5,2)==3; assert f.mul(3,4)==12; assert f.div(7,2)==3.5; assert f.idiv(7,2)==3; assert f.mod(7,3)==1
    assert f.pow_(2,10)==1024.0; assert f.neg(4)==-4; assert f.abs_(-3)==3; assert f.min_(2,9)==2; assert f.max_(2,9)==9
    assert f.sqrt_(16.0)==4.0; assert f.sign(-8)==-1; assert f.sign(0)==0; assert f.even(4) and f.odd(5)
def test_rng_deterministic():
    a=f.rng_stream("futhark",4); b=f.rng_replay("futhark",4); assert a==b; assert all(0.0<x<1.0 for x in a); assert f.rng_uniform("futhark",4)==a
def test_composition_dot_product():
    xs=[1,2,3]; ys=[4,5,6]
    assert f.reduce_(lambda a,b: a+b,0,f.map2(lambda x,y: x*y,xs,ys))==32
    assert f.scan(lambda a,b: a+b,0,f.filter_(lambda x: x>1,xs))==[2,5]
