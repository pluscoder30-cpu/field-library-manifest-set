
import nocloningtheoremfield as S

def test_inner(): assert S.inner_product([1,2,3],[4,5,6])==32
def test_norm(): assert S.norm_squared([3,4])==25
def test_total_overlap(): assert S.total_overlap([10,20,30])==60
def test_max_overlap(): assert S.max_overlap([10,45,30])==45 and S.max_overlap([])==0
def test_min_overlap(): assert S.min_overlap([10,45,30])==10 and S.min_overlap([])==0
def test_orth(): assert S.is_orthogonal([1,0],[0,1]) is True and S.is_orthogonal([1,1],[1,0]) is False
def test_identical(): assert S.count_identical([1,2,3],[1,9,3])==2
def test_first_diff(): assert S.first_different([1,2,3],[1,9,3])==1 and S.first_different([1,2],[1,2])==-1
def test_same(): assert S.is_same_state([1,2,3],[1,2,3]) is True and S.is_same_state([1,2],[1,9]) is False
def test_fidelity_num(): assert S.copy_fidelity_numerator([1,2],[3,4])==121
def test_cdiff_and_total(): assert S.coefficient_difference(9,4)==5 and S.total_coefficients([1,2,3])==6
def test_norm_state(): assert S.is_normalized_state([6,8]) is True and S.is_normalized_state([1,1]) is False
def test_nonzero_and_ordered():
    assert S.count_nonzero([0,5,0,7])==2
    S.inner_product([1],[1]); assert S.last_call_ordered() is True
