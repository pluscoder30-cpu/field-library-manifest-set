
import holoscanfield as S
def test_count(): assert S.application_count([1,1,1,1])==4
def test_total_a(): assert S.total_operators([11,22,33])==66
def test_max_a(): assert S.max_operators([11,55,33])==55 and S.max_operators([])==0
def test_min_a(): assert S.min_operators([11,55,33])==11 and S.min_operators([])==0
def test_total_b(): assert S.total_ports([3,5,2])==10
def test_max_b(): assert S.max_ports([3,9,2])==9 and S.max_ports([])==0
def test_min_b(): assert S.min_ports([3,9,2])==2 and S.min_ports([])==0
def test_eq_count(): assert S.count_operator([11,42,22,42],42)==2 and S.count_operator([11,22],42)==0
def test_is_eq(): assert S.is_operator(42,42) is True and S.is_operator(11,42) is False
def test_first(): assert S.first_operator([11,42,22],42)==1 and S.first_operator([11,22],42)==-1
def test_over(): assert S.count_over_ports([3,12,5],10)==1
def test_div(): assert S.operators_per_fragment(1000,10)==100 and S.operators_per_fragment(1000,0)==0 and S.total_operators_per_fragment([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_ports(1024,512) is True and S.has_ports(256,512) is False
    S.application_count([1]); assert S.last_call_ordered() is True
