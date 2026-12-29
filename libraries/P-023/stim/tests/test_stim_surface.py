import stimfield as S
def test_count(): assert S.detector_count([1,1,1,1])==4
def test_total_a(): assert S.total_detector([11,22,33])==66
def test_max_a(): assert S.max_detector([11,55,33])==55 and S.max_detector([])==0
def test_min_a(): assert S.min_detector([11,55,33])==11 and S.min_detector([])==0
def test_total_b(): assert S.total_shot([3,5,2])==10
def test_max_b(): assert S.max_shot([3,9,2])==9 and S.max_shot([])==0
def test_min_b(): assert S.min_shot([3,9,2])==2 and S.min_shot([])==0
def test_eq_count(): assert S.count_detector([11,42,22,42],42)==2 and S.count_detector([11,22],42)==0
def test_is_eq(): assert S.is_detector(42,42) is True and S.is_detector(11,42) is False
def test_first(): assert S.first_detector([11,42,22],42)==1 and S.first_detector([11,22],42)==-1
def test_over(): assert S.count_over_shot([3,12,5],10)==1
def test_div(): assert S.detectors_per_shot(1000,10)==100 and S.detectors_per_shot(1000,0)==0 and S.total_detectors_per_shot([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_detector(1024,512) is True and S.has_detector(256,512) is False
    S.detector_count([1]); assert S.last_call_ordered() is True
