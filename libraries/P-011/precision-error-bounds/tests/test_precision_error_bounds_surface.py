
import precisionfield as S
def test_total_bound(): assert S.total_bound([3,4,5])==12
def test_max_bound(): assert S.max_bound([3,9,5])==9 and S.max_bound([])==0
def test_worst(): assert S.worst_error([2,-8,3])==8 and S.worst_error([])==0
def test_within(): assert S.count_within([2,-8,3],5)==2
def test_all_within(): assert S.all_within([2,-3],5) is True and S.all_within([2,-8],5) is False
def test_margin(): assert S.bound_margin([2,-8,3],10)==2
def test_bounded(): assert S.is_bounded([2,-8],8) is True and S.is_bounded([2,-8],7) is False
def test_total_error(): assert S.total_error([2,-8,3])==13
def test_within_all(): assert S.count_within([1,2],5)==2
def test_margin_neg(): assert S.bound_margin([9],5)==-4
def test_bound_empty(): assert S.total_bound([])==0
def test_all_empty(): assert S.all_within([],5) is True
def test_ordered():
    S.total_bound([1]); assert S.last_call_ordered() is True
