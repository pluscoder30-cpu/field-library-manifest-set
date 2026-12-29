
import residualfield as S
def test_total(): assert S.total_residual([2,-5,3])==10
def test_signed(): assert S.signed_total([2,-5,3])==0
def test_max(): assert S.max_residual([2,-5,3])==5 and S.max_residual([])==0
def test_above(): assert S.count_above([2,-5,3],3)==1
def test_passes(): assert S.passes([2,-5,3],5) is True and S.passes([2,-5,3],4) is False
def test_first_failure(): assert S.first_failure([2,-5,3],3)==1 and S.first_failure([1,2],5)==-1
def test_count(): assert S.residual_count([1,2,3])==3
def test_min(): assert S.min_residual([2,-5,3])==2 and S.min_residual([])==0
def test_above_none(): assert S.count_above([1,2],5)==0
def test_pass_empty(): assert S.passes([],0) is True
def test_first_zero(): assert S.first_failure([9,1],5)==0
def test_signed2(): assert S.signed_total([10,-3])==7
def test_ordered():
    S.total_residual([1]); assert S.last_call_ordered() is True
