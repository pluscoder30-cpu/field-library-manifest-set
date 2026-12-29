

import statbenchfield as S
def test_total(): assert S.total_time([4,6,10])==20
def test_max(): assert S.max_time([4,6,10])==10 and S.max_time([])==0
def test_min(): assert S.min_time([4,6,10])==4 and S.min_time([])==0
def test_above(): assert S.count_above([4,6,10],5)==2
def test_within(): assert S.within_limit([4,6],10) is True and S.within_limit([4,60],10) is False
def test_first(): assert S.first_above([4,6,10],5)==1 and S.first_above([1,2],9)==-1
def test_count(): assert S.sample_count([1,2,3,4])==4
def test_spread(): assert S.spread([4,6,10])==6 and S.spread([])==0
def test_signed(): assert S.signed_total([10,-3])==7
def test_above_none(): assert S.count_above([1,2],9)==0
def test_within_empty(): assert S.within_limit([],0) is True
def test_first_zero(): assert S.first_above([9,1],5)==0
def test_ordered():
    S.sample_count([1]); assert S.last_call_ordered() is True
