

import shorsalgorithmfield as S
def test_count(): assert S.register_count([4,4,4])==3
def test_total_multiples(): assert S.total_modular_multiple([7,14,21])==42
def test_max_multiple(): assert S.max_modular_multiple([7,28,14])==28 and S.max_modular_multiple([])==0
def test_min_multiple(): assert S.min_modular_multiple([7,28,14])==7 and S.min_modular_multiple([])==0
def test_total_periods(): assert S.total_period_count([4,6,2])==12
def test_max_period(): assert S.max_period_count([4,10,2])==10 and S.max_period_count([])==0
def test_min_period(): assert S.min_period_count([4,10,2])==2 and S.min_period_count([])==0
def test_period_count_eq(): assert S.count_period_value([4,6,4,2],4)==2 and S.count_period_value([6,2],4)==0
def test_is_period(): assert S.is_period_value(4,4) is True and S.is_period_value(6,4) is False
def test_first_period(): assert S.first_period_value([6,4,2],4)==1 and S.first_period_value([6,2],4)==-1
def test_over_period(): assert S.count_over_period([4,12,6],10)==1
def test_convergent_index(): assert S.convergent_index(300,3)==100 and S.convergent_index(300,0)==0 and S.total_convergent_index([300,270],[3,3])==190
def test_sufficient_and_ordered():
    assert S.is_sufficient_period(6,4) is True and S.is_sufficient_period(2,4) is False
    S.register_count([1]); assert S.last_call_ordered() is True
