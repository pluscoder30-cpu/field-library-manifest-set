
import laplacetidalequationsfield as S
def test_count(): assert S.harmonic_count([1400,2000,1200])==3
def test_total_a(): assert S.total_amplitude([1400,2000,1200])==4600
def test_max_a(): assert S.max_amplitude([1400,2100,1200])==2100 and S.max_amplitude([])==0
def test_min_a(): assert S.min_amplitude([1400,2100,1200])==1200 and S.min_amplitude([])==0
def test_total_b(): assert S.total_period([12,11,13])==36
def test_max_b(): assert S.max_period([12,14,11])==14 and S.max_period([])==0
def test_min_b(): assert S.min_period([12,14,11])==11 and S.min_period([])==0
def test_over_count(): assert S.count_over_amplitude([1400,2300,1200],2000)==1 and S.count_over_amplitude([1000],2000)==0
def test_is_over(): assert S.is_over_amplitude(2300,2000) is True and S.is_over_amplitude(2000,2000) is False
def test_first_over(): assert S.first_over_amplitude([1400,2300],2000)==1 and S.first_over_amplitude([1400],2000)==-1
def test_index(): assert S.tidal_index(1400,12)==116 and S.tidal_index(1400,0)==0
def test_total_index(): assert S.total_tidal([1400,1200],[14,12])==200
def test_judge_and_ordered():
    assert S.is_calm(1400,2200) is True and S.is_calm(2300,2200) is False
    S.harmonic_count([1]); assert S.last_call_ordered() is True
