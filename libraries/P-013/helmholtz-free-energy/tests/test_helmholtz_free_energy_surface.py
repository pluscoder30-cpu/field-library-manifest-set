

import helmholtzfreeenergyfield as S
def test_count(): assert S.sample_count([2500,1800,900])==3
def test_total_internal(): assert S.total_internal_energy([2500,1800,900])==5200
def test_max_internal(): assert S.max_internal_energy([2500,3400,900])==3400 and S.max_internal_energy([])==0
def test_min_internal(): assert S.min_internal_energy([2500,3400,900])==900 and S.min_internal_energy([])==0
def test_total_entropy(): assert S.total_entropy_term([700,500,200])==1400
def test_max_entropy(): assert S.max_entropy_term([700,950,200])==950 and S.max_entropy_term([])==0
def test_min_entropy(): assert S.min_entropy_term([700,950,200])==200 and S.min_entropy_term([])==0
def test_over_count(): assert S.count_over_energy([2500,4100,900],3000)==1 and S.count_over_energy([100],3000)==0
def test_is_over(): assert S.is_over_energy(4100,3000) is True and S.is_over_energy(3000,3000) is False
def test_first_over(): assert S.first_over_energy([2500,4100],3000)==1 and S.first_over_energy([2500],3000)==-1
def test_helmholtz_index(): assert S.helmholtz_index(1800,9)==200 and S.helmholtz_index(1800,0)==0
def test_total_helmholtz_index(): assert S.total_helmholtz_index([1800,1500],[9,10])==350
def test_below_and_ordered():
    assert S.is_below_limit(1500,2000) is True and S.is_below_limit(2600,2000) is False
    S.sample_count([1]); assert S.last_call_ordered() is True
