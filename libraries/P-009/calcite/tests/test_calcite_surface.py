import calcitefield as C
R=[(1,"a",10.0),(2,"b",20.0),(3,"a",30.0)]
def test_select(): assert C.select(R,lambda r: r[1]=="a")==[(1,"a",10.0),(3,"a",30.0)]
def test_project(): assert C.project(R,[0,2])==[(1,10.0),(2,20.0),(3,30.0)]
def test_union(): assert C.union([(1,),(2,)],[(2,),(3,)])==[(1,),(2,),(3,)]
def test_intersect_difference(): assert C.intersect([(1,),(2,)],[(2,),(3,)])==[(2,)] and C.difference([(1,),(2,)],[(2,)])==[(1,)]
def test_join(): assert C.join([(1,"x"),(2,"y")],[(1,100),(3,300)],0,0)==[(1,"x",1,100)]
def test_aggregate(): assert C.aggregate(R,2,"sum")==60.0 and C.aggregate(R,2,"count")==3 and C.aggregate(R,2,"avg")==20.0 and C.aggregate(R,2,"min")==10.0 and C.aggregate(R,2,"max")==30.0
def test_group(): assert C.group_aggregate(R,1,2,"sum")=={"a":40.0,"b":20.0}
def test_sort(): assert C.sort_rows([(2,),(1,)],0)==[(1,),(2,)]
def test_cost(): assert C.estimate_cost(R,[0,1])==6.0
def test_distinct(): assert C.distinct_count(R,1)==2
def test_table_state():
    t=C.RelTable(R); assert t.count()==3 and t.aggregate(2,"sum")==60.0 and t.select(lambda r: r[2]>15).count()==2
def test_ordered():
    C.aggregate(R,2,"sum"); assert C.last_call_ordered() is True
