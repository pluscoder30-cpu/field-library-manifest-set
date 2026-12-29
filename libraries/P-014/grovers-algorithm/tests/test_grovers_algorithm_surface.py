
import groversalgorithmfield as S

def test_size(): assert S.database_size([16,32,16])==64
def test_marked(): assert S.marked_count([0,1,0,1,1])==3
def test_unmarked(): assert S.unmarked_count([0,1,0,1,1])==2
def test_first(): assert S.first_marked([0,0,1,0])==2 and S.first_marked([0,0])==-1
def test_is_marked(): assert S.is_marked(1) is True and S.is_marked(0) is False
def test_iters(): assert S.total_iterations([3,3,4])==10
def test_calls(): assert S.oracle_calls([2,2])==4 and S.diffusion_calls([2,3])==5
def test_ops(): assert S.total_operations(4,5)==9
def test_maxidx(): assert S.max_index([3,17,9])==17 and S.max_index([])==0
def test_minidx(): assert S.min_index([3,17,9])==3 and S.min_index([])==0
def test_over(): assert S.count_over_size([16,64,32],32)==1
def test_diff_and_exh(): assert S.search_space_difference(64,16)==48 and S.is_exhaustive(4,4) is True and S.is_exhaustive(3,4) is False
def test_ordered():
    S.marked_count([1]); assert S.last_call_ordered() is True
