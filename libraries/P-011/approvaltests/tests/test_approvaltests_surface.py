
import approvalfield as S
def test_match(): assert S.match_count([1,2,3],[1,9,3])==2
def test_mismatch(): assert S.mismatch_count([1,2,3],[1,9,3])==1
def test_is_approved(): assert S.is_approved([1,2],[1,2]) is True and S.is_approved([1,2],[1,3]) is False
def test_first(): assert S.first_mismatch([1,2,3],[1,9,3])==1 and S.first_mismatch([1,2],[1,2])==-1
def test_lines(): assert S.total_lines([5,5,5,5])==4
def test_approved_total(): assert S.approved_total([1,2,3])==6
def test_received_total(): assert S.received_total([1,9,3])==13
def test_diff(): assert S.total_difference([1,2,3],[1,9,3])==7
def test_match_all(): assert S.match_count([4,4],[4,4])==2 and S.mismatch_count([4,4],[4,4])==0
def test_len_mismatch(): assert S.is_approved([1,2,3],[1,2]) is False
def test_empty(): assert S.match_count([],[])==0 and S.is_approved([],[]) is True
def test_first_zero(): assert S.first_mismatch([9],[1])==0
def test_ordered():
    S.total_lines([1]); assert S.last_call_ordered() is True
