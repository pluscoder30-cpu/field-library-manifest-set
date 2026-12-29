import postgresqlfield as P
R=[(1,"a",10.0),(2,"b",20.0),(3,"a",30.0)]
def test_pages(): assert P.pages_for_rows(1000,100)==13 and P.pages_for_rows(0,100)==0
def test_seq_cost(): assert abs(P.seq_scan_cost(10,1000)-20.0)<1e-9
def test_index_cost(): assert abs(P.index_scan_cost(1000)-9.0)<1e-9
def test_catalogue(): assert P.catalogue_count(["table","index","table","view"],"table")==2
def test_aggregate(): assert P.aggregate(R,2,"sum")==60.0 and P.aggregate(R,2,"avg")==20.0 and P.aggregate(R,2,"count")==3
def test_group(): assert P.group_by(R,1,2,"sum")=={"a":40.0,"b":20.0}
def test_distinct(): assert P.distinct_count(R,1)==2
def test_limit_offset(): assert P.limit_offset([1,2,3,4,5],2,offset=1)==[2,3]
def test_tuple_width(): assert P.tuple_width([4,4,8])==40
def test_catalogue_state():
    c=P.Catalogue(["table","index","table"]); assert c.total()==3 and c.count("table")==2 and c.count("view")==0
def test_ordered():
    P.aggregate(R,2,"sum"); assert P.last_call_ordered() is True
def test_minmax(): assert P.aggregate(R,2,"min")==10.0 and P.aggregate(R,2,"max")==30.0
