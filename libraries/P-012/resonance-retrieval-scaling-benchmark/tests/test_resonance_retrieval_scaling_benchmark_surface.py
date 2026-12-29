

import resonancebenchfield as S
def test_hits(): assert S.total_hits([3,4,5])==12
def test_latency(): assert S.total_latency([10,20,30])==60
def test_max(): assert S.max_latency([10,20,30])==30 and S.max_latency([])==0
def test_min(): assert S.min_latency([10,20,30])==10 and S.min_latency([])==0
def test_over(): assert S.count_over([10,20,30],15)==2
def test_within(): assert S.within_budget([10,20],30) is True and S.within_budget([10,40],30) is False
def test_first(): assert S.first_over([10,20,30],15)==1 and S.first_over([1,2],9)==-1
def test_count(): assert S.query_count([1,2,3])==3
def test_spread(): assert S.spread([10,20,30])==20 and S.spread([])==0
def test_over_none(): assert S.count_over([1,2],9)==0
def test_within_empty(): assert S.within_budget([],0) is True
def test_first_zero(): assert S.first_over([9,1],5)==0
def test_ordered():
    S.query_count([1]); assert S.last_call_ordered() is True
