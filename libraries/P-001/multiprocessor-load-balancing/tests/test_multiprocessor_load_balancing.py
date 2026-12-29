
from multiprocessor_load_balancing import LoadBalancer
def test_assign_least_loaded():
    b=LoadBalancer(2); assert b.assign("a",10)==0; assert b.assign("b",5)==1; assert b.assign("c",1)==1
def test_loads_and_mean():
    b=LoadBalancer(2); b.assign("a",4); b.assign("b",6); assert sorted(b.loads())==[4.0,6.0] and b.mean_load()==5.0
def test_migrate_balances():
    b=LoadBalancer(3)
    for t,l in [("t1",9),("t2",8),("t3",7),("t4",1),("t5",1),("t6",1)]: b.assign(t,l)
    before=b.imbalance(); b.migrate(); assert b.imbalance()<=before
def test_migrate_from_skewed_manual():
    b=LoadBalancer(2); b.procs[0]=[("a",6.0),("b",6.0),("c",6.0)]; b.procs[1]=[]
    moves=b.migrate(); assert moves and b.loads()==[12.0,6.0] or b.imbalance()<18
def test_remove():
    b=LoadBalancer(2); b.assign("x",3); assert b.remove("x") and not b.remove("x")
def test_spacing_ladder_increases():
    b=LoadBalancer(3); assert b.spacing(0)<b.spacing(1)<b.spacing(2)
def test_zero_processors_rejected():
    import pytest
    with pytest.raises(ValueError): LoadBalancer(0)
def test_assignment_map_complete():
    b=LoadBalancer(2); b.assign("a",1); b.assign("b",2); assert set(b.assignment())=={"a","b"}
