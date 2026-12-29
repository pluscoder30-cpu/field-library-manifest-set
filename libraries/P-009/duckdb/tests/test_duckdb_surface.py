import duckdbfield as D
R=[(1,"a",10.0),(2,"b",20.0),(3,"a",30.0),(4,"b",40.0)]
def test_count(): assert D.count_rows(R)==4
def test_aggregate(): assert D.aggregate(R,2,"sum")==100.0 and D.aggregate(R,2,"avg")==25.0 and D.aggregate(R,2,"count")==4
def test_group(): assert D.group_by(R,1,2,"sum")=={"a":40.0,"b":60.0}
def test_filter(): assert D.filter_rows(R,lambda r: r[2]>=30)==[(3,"a",30.0),(4,"b",40.0)]
def test_order_limit(): assert D.order_limit(R,2,2,desc=True)==[(4,"b",40.0),(3,"a",30.0)]
def test_join_count(): assert D.join_count([(1,),(2,)],[(1,),(1,),(3,)],0,0)==2
def test_distinct(): assert D.distinct_count(R,1)==2
def test_stddev(): assert abs(D.stddev([(0,0,0.0),(0,0,2.0)],2)-1.0)<1e-9
def test_median(): assert D.median(R,2)==25.0
def test_table_state():
    t=D.Table(R); assert t.count()==4 and t.aggregate(2,"sum")==100.0 and t.aggregate(2,"avg")==25.0
def test_ordered():
    D.aggregate(R,2,"sum"); assert D.last_call_ordered() is True
def test_minmax(): assert D.aggregate(R,2,"min")==10.0 and D.aggregate(R,2,"max")==40.0
