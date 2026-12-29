
import beamfield as B
def test_square(): assert B.par_do_square([1,2,3])==[1,4,9]
def test_filter(): assert B.par_do_filter_above([1,5,2,8],3)==[5,8]
def test_flatten(): assert B.flatten([[1,2],[3],[]])==[1,2,3]
def test_distinct(): assert B.distinct([2,1,2,3,1])==[2,1,3]
def test_group_by_key(): assert B.group_by_key([["a",1],["b",2],["a",3]])==[["a",[1,3]],["b",[2]]]
def test_sum_by_key(): assert B.sum_by_key([["a",1],["b",2],["a",3]])==[["a",4],["b",2]]
def test_combine_sum(): assert B.combine_sum([1,2,3,4])==10
def test_combine_mean(): assert B.combine_mean([1,2,3,4])==2.5
def test_combine_count(): assert B.combine_count([7,7,7])==3
def test_window_counts(): assert B.window_counts([10,20,30,40,50],2)==[[0,2],[1,2],[2,1]]
def test_top_n(): assert B.top_n([3,9,1,7],2)==[9,7]
def test_pipeline_total(): assert B.pipeline_total([-2,3,4])==25
def test_ordered():
    B.combine_sum([1]); assert B.last_call_ordered() is True
