import xsimdfield as X
def test_load_store_size():
 b=X.batch([1.,2.,3.,4.]); assert b.size()==4 and b.store()==[1.,2.,3.,4.]
def test_broadcast(): assert X.Batch.broadcast(2.5,3).to_list()==[2.5,2.5,2.5]
def test_add_sub():
 a=X.batch([1.,2.,3.]); b=X.batch([10.,20.,30.]); assert a.add(b).to_list()==[11.,22.,33.] and b.sub(a).to_list()==[9.,18.,27.]
def test_mul_div_scalar():
 a=X.batch([2.,4.,8.]); assert a.mul(2.).to_list()==[4.,8.,16.] and a.div(2.).to_list()==[1.,2.,4.]
def test_neg_abs():
 a=X.batch([-1.,2.,-3.]); assert a.abs().to_list()==[1.,2.,3.] and a.neg().to_list()==[1.,-2.,3.]
def test_min_max():
 a=X.batch([1.,5.,3.]); b=X.batch([4.,2.,3.]); assert a.minimum(b).to_list()==[1.,2.,3.] and a.maximum(b).to_list()==[4.,5.,3.]
def test_sqrt(): assert X.batch([1.,4.,9.]).sqrt().to_list()==[1.,2.,3.]
def test_horizontal():
 a=X.batch([1.,2.,3.,4.]); assert a.hadd()==10.0 and a.hmin()==1.0 and a.hmax()==4.0
def test_select():
 a=X.batch([1.,2.,3.]); b=X.batch([10.,20.,30.]); assert a.select([True,False,True],b).to_list()==[1.,20.,3.]
def test_eq_mask(): assert X.batch([1.,2.]).eq_mask(X.batch([1.,3.]))==[True,False]
def test_chain(): assert X.batch([1.,2.]).add(X.batch([1.,1.])).mul(3.).to_list()==[6.,9.]
def test_batch_bool(): assert X.batch_bool([1,0,True])==[True,False,True]
