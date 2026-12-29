import rayonfield as Y
def test_map_collect(): assert Y.par_iter([1,2,3]).map(lambda x: x*2).collect()==[2,4,6]
def test_filter(): assert Y.par_iter(range(8)).filter(lambda x: x%2==0).collect()==[0,2,4,6]
def test_sum_count_min_max():
 p=Y.par_iter([3.,1.,4.]); assert p.sum()==8.0 and p.count()==3 and p.min()==1.0 and p.max()==4.0
def test_for_each_order():
 seen=[]; Y.par_iter([5,6,7]).for_each(lambda x: seen.append(x)); assert seen==[5,6,7]
def test_find_any(): assert Y.par_iter([1,3,4]).find_any(lambda x: x%2==0)==4 and Y.par_iter([1,3]).find_any(lambda x: x%2==0) is None
def test_reduce(): assert Y.par_iter([1,2,3,4]).reduce(0,lambda a,b: a+b)==10
def test_join(): assert Y.join(lambda: 1+1, lambda: "ab".upper())==(2,"AB")
def test_scope_spawn():
 seen=[]
 def body(s): s.spawn(lambda: seen.append(7))
 Y.scope(body); assert seen==[7]
def test_par_sort_and_iter_sort(): assert Y.par_sort([3,1,2])==[1,2,3] and Y.par_iter([3,1,2]).sort().collect()==[1,2,3]
def test_chunks_windows(): assert Y.par_chunks([1,2,3,4,5],2)==[[1,2],[3,4],[5]] and Y.par_windows([1,2,3],2)==[[1,2],[2,3]]
def test_map_filter_chain(): assert Y.par_iter(range(6)).map(lambda x: x+1).filter(lambda x: x>3).collect()==[4,5,6]
