
import quantumfouriertransformfield as S

def test_count(): assert S.state_count([1,2,3,4])==4
def test_totals(): assert S.total_real([1,2,3])==6 and S.total_imag([4,-1,2])==5
def test_comp_re(): assert S.component_real([1,2,3],[4,5,6])==32
def test_comp_im(): assert S.component_imag([2,1],[3,4])==10
def test_norm(): assert S.norm_squared([3,4])==25
def test_max(): assert S.max_amplitude([5,17,7])==17 and S.max_amplitude([])==0
def test_min(): assert S.min_amplitude([5,17,7])==5 and S.min_amplitude([])==0
def test_first_nz(): assert S.first_nonzero([0,0,7,1])==2 and S.first_nonzero([0,0])==-1
def test_count_nz(): assert S.count_nonzero([0,5,0,7])==2
def test_total_mag(): assert S.total_component_magnitude([3,1],[4,2])==30
def test_norm_state(): assert S.is_normalized_state([6,8]) is True and S.is_normalized_state([1,1]) is False
def test_diff_and_over(): assert S.amplitude_difference(17,5)==12 and S.count_amplitude_over([5,17,7],10)==1
def test_ordered():
    S.state_count([1]); assert S.last_call_ordered() is True
