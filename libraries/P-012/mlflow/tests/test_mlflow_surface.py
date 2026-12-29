
import mlflowfield as S
def test_count(): assert S.run_count([10,20,30])==3 and S.run_count([])==0
def test_total(): assert S.metric_total([10,20,30])==60
def test_max(): assert S.max_metric([10,45,30])==45 and S.max_metric([])==0
def test_min(): assert S.min_metric([10,45,30])==10 and S.min_metric([])==0
def test_exceed(): assert S.exceed_count([5,15,25],10)==2 and S.exceed_count([1,2],10)==0
def test_isex(): assert S.is_exceed(20,10) is True and S.is_exceed(10,10) is False
def test_first(): assert S.first_exceed_index([5,15,25],10)==1 and S.first_exceed_index([1,2],10)==-1
def test_total2(): assert S.param_total([5,7,8])==20
def test_count2(): assert S.param_count([5,7,8,9])==4
def test_batch(): assert S.run_batches(10,3)==4 and S.run_batches(9,3)==3 and S.run_batches(0,3)==0
def test_diffs(): assert S.metric_delta(100,87)==13 and S.headroom(512,500)==12
def test_within(): assert S.within_limit(50,50) is True and S.within_limit(51,50) is False
def test_ordered():
    S.run_count([1]); assert S.last_call_ordered() is True
