

import partitionfunctionfield as S
def test_count(): assert S.state_count([100,200,300])==3
def test_total_energy(): assert S.total_state_energy([100,200,300])==600
def test_max_energy(): assert S.max_state_energy([100,450,300])==450 and S.max_state_energy([])==0
def test_min_energy(): assert S.min_state_energy([100,450,300])==100 and S.min_state_energy([])==0
def test_total_weight(): assert S.total_weight([800,600,400])==1800
def test_max_weight(): assert S.max_weight([800,950,400])==950 and S.max_weight([])==0
def test_min_weight(): assert S.min_weight([800,950,400])==400 and S.min_weight([])==0
def test_over_count(): assert S.count_over_weight([800,1200,400],1000)==1 and S.count_over_weight([100],1000)==0
def test_is_over(): assert S.is_over_weight(1200,1000) is True and S.is_over_weight(1000,1000) is False
def test_first_over(): assert S.first_over_weight([800,1200],1000)==1 and S.first_over_weight([800],1000)==-1
def test_probability_index(): assert S.probability_index(900,9)==100 and S.probability_index(900,0)==0
def test_total_probability(): assert S.total_probability_index([900,800],[9,8])==200
def test_below_and_ordered():
    assert S.is_below_partition(1500,1800) is True and S.is_below_partition(2000,1800) is False
    S.state_count([1]); assert S.last_call_ordered() is True
