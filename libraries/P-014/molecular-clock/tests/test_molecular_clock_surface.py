
import molecularclockfield as S

def test_diff_count(): assert S.sequence_difference_count([1,2,3,4],[1,9,3,9])==2
def test_total(): assert S.total_substitutions([5,7,8])==20
def test_max(): assert S.max_substitutions([5,17,8])==17 and S.max_substitutions([])==0
def test_min(): assert S.min_substitutions([5,17,8])==5 and S.min_substitutions([])==0
def test_div_time(): assert S.divergence_time(120,3)==20 and S.divergence_time(120,0)==0
def test_rate(): assert S.estimated_rate(120,20)==6 and S.estimated_rate(120,0)==0
def test_branch(): assert S.branch_length(120,4)==30 and S.branch_length(120,0)==0
def test_total_branch(): assert S.total_branch_length([120,90],[4,3])==60
def test_over(): assert S.count_over_threshold([5,17,8],10)==1
def test_first_over(): assert S.first_over_threshold([5,17,8],10)==1 and S.first_over_threshold([5,8],10)==-1
def test_clocklike(): assert S.is_clocklike(6,6) is True and S.is_clocklike(6,5) is False
def test_diff_and_ages(): assert S.substitution_difference(30,12)==18 and S.total_calibration_age([10,20,30])==60
def test_diverged_and_ordered():
    assert S.is_diverged(50,10) is True and S.is_diverged(5,10) is False
    S.total_substitutions([1]); assert S.last_call_ordered() is True
