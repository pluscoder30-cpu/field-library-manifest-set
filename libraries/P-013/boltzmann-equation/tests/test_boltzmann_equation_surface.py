

import boltzmannequationfield as S
def test_count(): assert S.state_count([500,800,300])==3
def test_total_energy(): assert S.total_energy([500,800,300])==1600
def test_max_energy(): assert S.max_energy([500,900,300])==900 and S.max_energy([])==0
def test_min_energy(): assert S.min_energy([500,900,300])==300 and S.min_energy([])==0
def test_total_momentum(): assert S.total_momentum([20,30,10])==60
def test_max_momentum(): assert S.max_momentum([20,35,10])==35 and S.max_momentum([])==0
def test_min_momentum(): assert S.min_momentum([20,35,10])==10 and S.min_momentum([])==0
def test_over_count(): assert S.count_over_energy([500,1200,300],1000)==1 and S.count_over_energy([100],1000)==0
def test_is_over(): assert S.is_over_energy(1200,1000) is True and S.is_over_energy(1000,1000) is False
def test_first_over(): assert S.first_over_energy([500,1200],1000)==1 and S.first_over_energy([500],1000)==-1
def test_velocity_index(): assert S.velocity_index(1200,10)==120 and S.velocity_index(1200,0)==0
def test_total_velocity(): assert S.total_velocity_index([1200,900],[10,9])==220
def test_equilibrium_and_ordered():
    assert S.is_equilibrium(800,1000) is True and S.is_equilibrium(1200,1000) is False
    S.state_count([1]); assert S.last_call_ordered() is True
