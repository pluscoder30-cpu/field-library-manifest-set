
import quantumfidelityfield as S

def test_overlap(): assert S.overlap([1,2,3],[4,5,6])==32
def test_fidelity(): assert S.fidelity_from_overlap(11)==121
def test_norm(): assert S.norm_squared([3,4])==25
def test_total_amp(): assert S.total_amplitude([5,-2,7])==10
def test_max_amp(): assert S.max_amplitude([5,17,7])==17 and S.max_amplitude([])==0
def test_min_amp(): assert S.min_amplitude([5,17,7])==5 and S.min_amplitude([])==0
def test_nonzero(): assert S.count_nonzero([0,5,0,7])==2
def test_trace(): assert S.trace_overlap([10,20,12])==42
def test_fdiff(): assert S.fidelity_difference(90,40)==50
def test_close(): assert S.is_close(95,90) is True and S.is_close(80,90) is False
def test_over(): assert S.count_amplitude_over([5,17,7],10)==1 and S.first_amplitude_over([5,17,7],10)==1
def test_norm_state(): assert S.is_normalized_state([6,8]) is True and S.is_normalized_state([2,2]) is False
def test_total_fid_and_ordered():
    assert S.total_fidelity([40,35,25])==100
    S.overlap([1],[1]); assert S.last_call_ordered() is True
