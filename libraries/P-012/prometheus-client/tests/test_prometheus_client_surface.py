
import prometheusclientfield as S
def test_count(): assert S.sample_count([10,20,30])==3 and S.sample_count([])==0
def test_total(): assert S.total_value([10,20,30])==60
def test_max(): assert S.max_value([10,45,30])==45 and S.max_value([])==0
def test_min(): assert S.min_value([10,45,30])==10 and S.min_value([])==0
def test_exceed(): assert S.exceed_count([5,15,25],10)==2 and S.exceed_count([1,2],10)==0
def test_isex(): assert S.is_exceed(20,10) is True and S.is_exceed(10,10) is False
def test_first(): assert S.first_exceed_index([5,15,25],10)==1 and S.first_exceed_index([1,2],10)==-1
def test_total2(): assert S.series_total([5,7,8])==20
def test_count2(): assert S.series_count([5,7,8,9])==4
def test_batch(): assert S.bucket_batches(10,3)==4 and S.bucket_batches(9,3)==3 and S.bucket_batches(0,3)==0
def test_diffs(): assert S.counter_delta(100,87)==13 and S.headroom(512,500)==12
def test_within(): assert S.within_limit(50,50) is True and S.within_limit(51,50) is False
def test_ordered():
    S.sample_count([1]); assert S.last_call_ordered() is True
