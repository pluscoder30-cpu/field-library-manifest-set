

import gibbsfreeenergyfield as S
def test_count(): assert S.sample_count([3000,2000,1000])==3
def test_total_enthalpy(): assert S.total_enthalpy([3000,2000,1000])==6000
def test_max_enthalpy(): assert S.max_enthalpy([3000,4200,1000])==4200 and S.max_enthalpy([])==0
def test_min_enthalpy(): assert S.min_enthalpy([3000,4200,1000])==1000 and S.min_enthalpy([])==0
def test_total_entropy(): assert S.total_entropy_term([900,600,300])==1800
def test_max_entropy(): assert S.max_entropy_term([900,1100,300])==1100 and S.max_entropy_term([])==0
def test_min_entropy(): assert S.min_entropy_term([900,1100,300])==300 and S.min_entropy_term([])==0
def test_over_count(): assert S.count_over_enthalpy([3000,5200,1000],4000)==1 and S.count_over_enthalpy([100],4000)==0
def test_is_over(): assert S.is_over_enthalpy(5200,4000) is True and S.is_over_enthalpy(4000,4000) is False
def test_first_over(): assert S.first_over_enthalpy([3000,5200],4000)==1 and S.first_over_enthalpy([3000],4000)==-1
def test_gibbs_index(): assert S.gibbs_index(2100,10)==210 and S.gibbs_index(2100,0)==0
def test_total_gibbs_index(): assert S.total_gibbs_index([2100,1800],[10,9])==410
def test_below_and_ordered():
    assert S.is_below_limit(1800,2000) is True and S.is_below_limit(2500,2000) is False
    S.sample_count([1]); assert S.last_call_ordered() is True
