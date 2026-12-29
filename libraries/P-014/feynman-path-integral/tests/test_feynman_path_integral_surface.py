
import feynmanpathintegralfield as S

def test_count(): assert S.path_count([3,5,7])==3
def test_total(): assert S.total_action([3,5,7])==15
def test_min(): assert S.min_action([3,5,7])==3 and S.min_action([])==0
def test_max(): assert S.max_action([3,5,7])==7 and S.max_action([])==0
def test_adiff(): assert S.action_difference(9,4)==5
def test_under(): assert S.count_paths_under([3,5,7,2],5)==2
def test_first_under(): assert S.first_path_under([7,5,2],5)==2 and S.first_path_under([7,5],5)==-1
def test_amp_totals(): assert S.total_amplitude_real([1,2,3])==6 and S.total_amplitude_imag([4,-1,2])==5
def test_magsq(): assert S.amplitude_magnitude_squared(3,4)==25
def test_total_magsq(): assert S.total_magnitude_squared([3,1],[4,2])==30
def test_dominant(): assert S.is_dominant(2,5) is True and S.is_dominant(7,5) is False
def test_phase_and_at(): assert S.phase_difference(11,4)==7 and S.count_paths_at([3,5,3],3)==2
def test_ordered():
    S.path_count([1]); assert S.last_call_ordered() is True
