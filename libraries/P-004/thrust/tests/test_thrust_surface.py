import thrustfield as H
def test_sort(): assert H.sort([3,1,2])==[1,2,3] and H.stable_sort([2,1,2])==[1,2,2] and H.is_sorted([1,2,2])
def test_sort_by_key():
    k,v=H.sort_by_key([3,1,2],["c","a","b"]); assert k==[1,2,3] and v==["a","b","c"]
def test_copy_fill_generate():
    assert H.copy([1,2])==[1,2] and H.fill([0,0,0],9)==[9,9,9] and H.generate(4, lambda i: i*i)==[0,1,4,9]
def test_transform():
    assert H.transform([1,2,3], lambda x: x*2)==[2,4,6]
    assert H.transform2([1,2],[10,20], lambda a,b: a+b)==[11,22]
def test_reduce_inner():
    assert H.reduce([1,2,3,4])==10 and H.reduce([1,2],100)==103
    assert H.inner_product([1,2,3],[4,5,6])==32 and H.inner_product([1],[2],10)==12
def test_count_find():
    assert H.count([1,2,2,3],2)==2 and H.count_if([1,2,3,4], lambda x: x%2==0)==2
    assert H.find([5,6,7],6)==1 and H.find([5],9) is None and H.find_if([1,3,4], lambda x: x%2==0)==2
def test_equal_mismatch():
    assert H.equal([1,2],[1,2]) and not H.equal([1],[1,2])
    assert H.mismatch([1,2,3],[1,9,3])==1 and H.mismatch([1,2],[1,2]) is None
def test_adjacent_difference():
    assert H.adjacent_difference([1,4,9,16])==[1,3,5,7] and H.adjacent_difference([])==[]
def test_scans():
    assert H.inclusive_scan([1,2,3,4])==[1,3,6,10] and H.exclusive_scan([1,2,3,4])==[0,1,3,6]
    assert H.exclusive_scan([1,2],5)==[5,6]
def test_unique_reverse_extrema():
    assert H.unique([1,1,2,2,3,1])==[1,2,3,1] and H.reverse([1,2,3])==[3,2,1]
    assert H.min_element([3,1,2])==1 and H.max_element([3,1,2])==3
def test_partition_remove():
    t,f=H.partition([1,2,3,4], lambda x: x%2==0); assert t==[2,4] and f==[1,3]
    assert H.remove_if([1,2,3,4], lambda x: x>2)==[1,2]
def test_not_sorted(): assert not H.is_sorted([1,3,2]) and H.is_sorted([])
