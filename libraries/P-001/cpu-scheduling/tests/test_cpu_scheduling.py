
from cpu_scheduling import Task, Scheduler
T=lambda: [Task("A",3,priority=1,arrival=0),Task("B",2,priority=3,arrival=0),Task("C",4,priority=2,arrival=1)]
def test_fcfs_order():
    r=Scheduler("fcfs").run(T()); assert r["order"]==["A","B","C"] and r["makespan"]==9
def test_fcfs_timeline_contiguous():
    r=Scheduler("fcfs").run(T()); assert r["timeline"]==[("A",0,3),("B",3,5),("C",5,9)]
def test_rr_slices():
    r=Scheduler("round_robin",quantum=2).run([Task("A",5),Task("B",1)])
    assert r["timeline"]==[("A",0,2),("B",2,3),("A",3,5),("A",5,6)] and r["order"]==["B","A"]
def test_phi_priority():
    r=Scheduler("phi_priority").run(T()); assert r["order"][0]=="B"
def test_waiting():
    r=Scheduler("fcfs").run(T()); assert r["waiting"]=={"A":0,"B":3,"C":4}
def test_zero_burst_rejected():
    import pytest
    with pytest.raises(ValueError): Task("Z",0)
def test_arrival_gap():
    r=Scheduler("fcfs").run([Task("L",2,arrival=5)]); assert r["timeline"]==[("L",5,7)]
def test_bad_policy():
    import pytest
    with pytest.raises(ValueError): Scheduler("nope")
