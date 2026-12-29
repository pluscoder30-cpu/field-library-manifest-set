
import relationalalgebrafield as R
A=R.make_relation(["id","v"],[[1,10.0],[2,20.0],[3,30.0]])
B=R.make_relation(["id","v"],[[2,20.0],[4,40.0]])
def test_select(): assert R.select(A,1,"gt",15.0)["rows"]==[[2,20.0],[3,30.0]]
def test_select_eq(): assert R.select(A,0,"eq",2)["rows"]==[[2,20.0]]
def test_project(): assert R.project(A,[1])=={"schema":["v"],"rows":[[10.0],[20.0],[30.0]]}
def test_union(): assert R.count_rows(R.union(A,B))==4
def test_intersect(): assert R.intersect(A,B)["rows"]==[[2,20.0]]
def test_difference(): assert R.difference(A,B)["rows"]==[[1,10.0],[3,30.0]]
def test_cartesian(): assert R.count_rows(R.cartesian(A,B))==6
def test_join(): assert R.join_on(A,B,0,0)["rows"]==[[2,20.0,2,20.0]]
def test_rename(): assert R.rename(A,{0:"key"})["schema"]==["key","v"]
def test_count(): assert R.count_rows(A)==3
def test_sum(): assert R.sum_column(A,1)==60.0
def test_distinct():
    D=R.make_relation(["x"],[[1.0],[1.0],[2.0]]); assert R.count_rows(R.distinct(D))==2
def test_ordered():
    R.count_rows(A); assert R.last_call_ordered() is True and len(R.last_call_stamps())==2
