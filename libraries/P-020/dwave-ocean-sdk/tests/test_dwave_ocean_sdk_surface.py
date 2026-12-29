import oceanfield as S
def test_count(): assert S.sampler_count([1,1,1,1])==4
def test_total_a(): assert S.total_sampler([11,22,33])==66
def test_max_a(): assert S.max_sampler([11,55,33])==55 and S.max_sampler([])==0
def test_min_a(): assert S.min_sampler([11,55,33])==11 and S.min_sampler([])==0
def test_total_b(): assert S.total_problem([3,5,2])==10
def test_max_b(): assert S.max_problem([3,9,2])==9 and S.max_problem([])==0
def test_min_b(): assert S.min_problem([3,9,2])==2 and S.min_problem([])==0
def test_eq_count(): assert S.count_sampler([11,42,22,42],42)==2 and S.count_sampler([11,22],42)==0
def test_is_eq(): assert S.is_sampler(42,42) is True and S.is_sampler(11,42) is False
def test_first(): assert S.first_sampler([11,42,22],42)==1 and S.first_sampler([11,22],42)==-1
def test_over(): assert S.count_over_problem([3,12,5],10)==1
def test_div(): assert S.samplers_per_problem(1000,10)==100 and S.samplers_per_problem(1000,0)==0 and S.total_samplers_per_problem([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_sampler(1024,512) is True and S.has_sampler(256,512) is False
    S.sampler_count([1]); assert S.last_call_ordered() is True
