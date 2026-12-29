import onedplfield as dp
from onedplfield import seq, par, par_unseq, unseq
def test_policies():
    assert seq.name=="seq" and par.parallel is True and par_unseq.parallel is True and unseq.parallel is False
    assert repr(par)=="execution::par"
def test_sort():
    assert dp.sort(par, [5.0,1.0,4.0,2.0])==[1.0,2.0,4.0,5.0] and dp.sort(seq, [3,1,2])==[1,2,3]
def test_stable_sort_by_key():
    data=[(1,"b"),(0,"a"),(1,"a")]
    assert dp.stable_sort(par, data, key=lambda t: t[0])==[(0,"a"),(1,"b"),(1,"a")]
def test_transform():
    assert dp.transform(par, [1.0,2.0,3.0], lambda x: x*10.0)==[10.0,20.0,30.0]
    out=[0.0]*2; r=dp.transform(seq, [1.0,2.0], lambda x: x+1.0, ys=out); assert r is out and out==[2.0,3.0]
def test_transform2():
    assert dp.transform2(par_unseq, [1.0,2.0], [10.0,20.0], lambda a,b: a+b)==[11.0,22.0]
def test_reduce():
    assert dp.reduce(par, [1.0,2.0,3.0,4.0])==10.0 and dp.reduce(seq, [1.0,2.0], init=100.0)==103.0
    assert dp.reduce(par, [2.0,3.0,4.0], init=1.0, op=lambda a,b: a*b)==24.0
def test_scans():
    assert dp.inclusive_scan(par, [1.0,2.0,3.0,4.0])==[1.0,3.0,6.0,10.0]
    assert dp.exclusive_scan(par, [1.0,2.0,3.0,4.0])==[0.0,1.0,3.0,6.0]
    assert dp.exclusive_scan(seq, [1.0,2.0], init=5.0)==[5.0,6.0]
def test_for_each_and_fill_copy():
    seen=[]; dp.for_each(par, [1.0,2.0], seen.append); assert seen==[1.0,2.0]
    xs=[0.0]*3; dp.fill(par, xs, 7.0); assert xs==[7.0]*3 and dp.copy(seq, xs)==[7.0]*3
def test_count_and_find():
    xs=[1.0,2.0,2.0,3.0]
    assert dp.count(par, xs, 2.0)==2 and dp.count_if(par, xs, lambda x: x>1.5)==3
    assert dp.find_if(par, xs, lambda x: x==3.0)==3 and dp.find_if(par, xs, lambda x: x==9.0)==-1
def test_predicates():
    xs=[2.0,4.0,6.0]
    assert dp.all_of(par, xs, lambda x: x%2==0) and dp.any_of(par, xs, lambda x: x>5.0) and dp.none_of(par, xs, lambda x: x<0.0)
def test_sorted_and_extremes():
    assert dp.is_sorted(par, [1.0,2.0,2.0,3.0]) and not dp.is_sorted(par, [2.0,1.0])
    assert dp.min_element(par, [3.0,1.0,2.0])==1.0 and dp.max_element(par, [3.0,1.0,2.0])==3.0
def test_empty_range():
    assert dp.sort(par, [])==[] and dp.reduce(par, [])==0.0 and dp.inclusive_scan(par, [])==[]
