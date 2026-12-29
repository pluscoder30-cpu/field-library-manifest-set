
import conditioningfield as S
def test_max(): assert S.max_entry([3,-9,4])==9
def test_min_nz(): assert S.min_nonzero([0,5,-2,9])==2 and S.min_nonzero([0,0])==0
def test_ratio(): assert S.condition_ratio([2,10])==5000
def test_ratio_zero(): assert S.condition_ratio([0,0])==0
def test_backward(): assert S.backward_error([1,-7,3])==7
def test_total_res(): assert S.total_residual([1,-7,3])==11
def test_well(): assert S.is_well_conditioned([2,10],6000) is True and S.is_well_conditioned([2,10],4000) is False
def test_count_large(): assert S.count_large([1,-9,4],5)==1
def test_total(): assert S.entry_total([1,2,3])==6
def test_empty(): assert S.max_entry([])==0 and S.backward_error([])==0
def test_min_nz2(): assert S.min_nonzero([-4])==4
def test_ratio2(): assert S.condition_ratio([5])==1000
def test_ordered():
    S.entry_total([1]); assert S.last_call_ordered() is True
