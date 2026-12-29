import singularfield as S
def test_count(): assert S.ideal_count([1,1,1,1])==4
def test_total_a(): assert S.total_ideal([11,22,33])==66
def test_max_a(): assert S.max_ideal([11,55,33])==55 and S.max_ideal([])==0
def test_min_a(): assert S.min_ideal([11,55,33])==11 and S.min_ideal([])==0
def test_total_b(): assert S.total_term([3,5,2])==10
def test_max_b(): assert S.max_term([3,9,2])==9 and S.max_term([])==0
def test_min_b(): assert S.min_term([3,9,2])==2 and S.min_term([])==0
def test_eq_count(): assert S.count_ideal([11,42,22,42],42)==2 and S.count_ideal([11,22],42)==0
def test_is_eq(): assert S.is_ideal(42,42) is True and S.is_ideal(11,42) is False
def test_first(): assert S.first_ideal([11,42,22],42)==1 and S.first_ideal([11,22],42)==-1
def test_over(): assert S.count_over_term([3,12,5],10)==1
def test_div(): assert S.ideals_per_term(1000,10)==100 and S.ideals_per_term(1000,0)==0 and S.total_ideals_per_term([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_ideal(1024,512) is True and S.has_ideal(256,512) is False
    S.ideal_count([1]); assert S.last_call_ordered() is True
