

import quickcheckfield as S
def test_total(): assert S.total_shrinks([0,2,0,3])==5
def test_max(): assert S.max_shrinks([0,2,3])==3 and S.max_shrinks([])==0
def test_min(): assert S.min_shrinks([0,2,3])==0 and S.min_shrinks([])==0
def test_above(): assert S.count_above([0,2,0,3],1)==2
def test_all_within(): assert S.all_within([0,2,1],3) is True and S.all_within([0,9],3) is False
def test_first(): assert S.first_above([0,0,5],1)==2 and S.first_above([0,1],9)==-1
def test_count(): assert S.case_count([0,2,0,3])==4
def test_passed(): assert S.passed_count([0,2,0,3])==2
def test_failed(): assert S.failed_count([0,2,0,3])==2
def test_above_none(): assert S.count_above([0,1],1)==0
def test_all_empty(): assert S.all_within([],0) is True
def test_first_zero(): assert S.first_above([9,1],5)==0
def test_ordered():
    S.case_count([1]); assert S.last_call_ordered() is True
