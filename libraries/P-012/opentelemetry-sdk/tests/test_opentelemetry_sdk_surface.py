

import opentelemetrysdkfield as S
def test_span_count(): assert S.span_count([10,20,30])==3
def test_total_duration(): assert S.total_duration([10,20,30])==60
def test_max_duration(): assert S.max_duration([10,45,30])==45 and S.max_duration([])==0
def test_min_duration(): assert S.min_duration([10,45,30])==10 and S.min_duration([])==0
def test_error_count(): assert S.error_count([0,2,1,2])==2 and S.error_count([0,1])==0
def test_is_error(): assert S.is_error(2) is True and S.is_error(1) is False
def test_first_error(): assert S.first_error_index([0,1,2])==2 and S.first_error_index([0,1])==-1
def test_metric_total(): assert S.metric_total([5,7,8])==20
def test_metric_count(): assert S.metric_count([5,7,8,9])==4
def test_batch(): assert S.batch_count(10,3)==4 and S.batch_count(9,3)==3 and S.batch_count(0,3)==0 and S.batch_count(1,512)==1
def test_dropped(): assert S.dropped_count(100,87)==13 and S.queue_remaining(512,500)==12
def test_sampled(): assert S.sampled(10,50) is True and S.sampled(50,50) is False and S.sampled(90,50) is False
def test_ordered():
    S.span_count([1]); assert S.last_call_ordered() is True
