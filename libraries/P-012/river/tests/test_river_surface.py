
import riverfield as S
def test_count(): assert S.sample_count([5,6,7])==3
def test_total(): assert S.running_total([5,6,7])==18
def test_max(): assert S.running_max([5,42,7])==42 and S.running_max([])==0
def test_min(): assert S.running_min([5,42,7])==5 and S.running_min([])==0
def test_drift_count(): assert S.drift_count([5,90,7,95],50)==2 and S.drift_count([1,2],50)==0
def test_is_drift(): assert S.is_drift(90,50) is True and S.is_drift(50,50) is False
def test_first_drift(): assert S.first_drift_index([5,6,90],50)==2 and S.first_drift_index([1,2],50)==-1
def test_drift_total(): assert S.drift_total([5,90,7,95],50)==185
def test_mean(): assert S.mean_value([10,20,30])==20 and S.mean_value([10,21])==15 and S.mean_value([])==0
def test_total_exceeds(): assert S.total_exceeds([10,20],25) is True and S.total_exceeds([10,20],30) is False
def test_last(): assert S.last_value([5,6,7])==7 and S.last_value([])==0
def test_first_zero(): assert S.first_drift_index([99,1],50)==0
def test_ordered():
    S.sample_count([1]); assert S.last_call_ordered() is True
