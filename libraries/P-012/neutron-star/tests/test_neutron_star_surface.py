
import neutronstarfield as S
def test_count(): assert S.star_count([1400,2000,1200])==3
def test_total_mass(): assert S.total_mass([1400,2000,1200])==4600
def test_max_mass(): assert S.max_mass([1400,2100,1200])==2100 and S.max_mass([])==0
def test_min_mass(): assert S.min_mass([1400,2100,1200])==1200 and S.min_mass([])==0
def test_total_radius(): assert S.total_radius([12,11,13])==36
def test_max_radius(): assert S.max_radius([12,14,11])==14 and S.max_radius([])==0
def test_min_radius(): assert S.min_radius([12,14,11])==11 and S.min_radius([])==0
def test_over_count(): assert S.count_over_mass([1400,2300,1200],2000)==1 and S.count_over_mass([1000],2000)==0
def test_is_over(): assert S.is_over_mass(2300,2000) is True and S.is_over_mass(2000,2000) is False
def test_first_over(): assert S.first_over_mass([1400,2300],2000)==1 and S.first_over_mass([1400],2000)==-1
def test_compactness(): assert S.compactness_index(1400,12)==116 and S.compactness_index(1400,0)==0
def test_total_compactness(): assert S.total_compactness([1400,1200],[14,12])==200
def test_stable_and_ordered():
    assert S.is_stable(1400,2200) is True and S.is_stable(2300,2200) is False
    S.star_count([1]); assert S.last_call_ordered() is True
