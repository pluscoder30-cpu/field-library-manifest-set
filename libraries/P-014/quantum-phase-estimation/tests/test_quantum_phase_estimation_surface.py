
import quantumphaseestimationfield as S

def test_register(): assert S.register_size(3)==8 and S.register_size(0)==1
def test_denominator(): assert S.phase_denominator(4)==16
def test_num(): assert S.estimated_numerator(5,3)==5
def test_error(): assert S.phase_error(7,3)==4
def test_total_counts(): assert S.total_counts([10,40,20])==70
def test_max_count(): assert S.max_count([10,40,20])==40 and S.max_count([])==0
def test_most_freq(): assert S.most_frequent_outcome([10,40,20])==1
def test_outcomes(): assert S.count_outcomes([10,40,20])==3
def test_first_over(): assert S.first_count_over([10,40,20],30)==1 and S.first_count_over([10,20],30)==-1
def test_count_over(): assert S.count_over_threshold([10,40,20],15)==2
def test_accurate(): assert S.is_accurate(2,5) is True and S.is_accurate(7,5) is False
def test_scaled(): assert S.scaled_phase(1,4)==25 and S.scaled_phase(1,0)==0 and S.total_phase_numerators([1,2,3])==6
def test_qdiff_and_ordered():
    assert S.qubit_difference(5,3)==2
    S.total_counts([1]); assert S.last_call_ordered() is True
