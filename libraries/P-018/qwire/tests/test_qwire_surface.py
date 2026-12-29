
import qwirefield as S
def test_count(): assert S.circuit_count([1,1,1,1])==4
def test_total_a(): assert S.total_gate([11,22,33])==66
def test_max_a(): assert S.max_gate([11,55,33])==55 and S.max_gate([])==0
def test_min_a(): assert S.min_gate([11,55,33])==11 and S.min_gate([])==0
def test_total_b(): assert S.total_wire([3,5,2])==10
def test_max_b(): assert S.max_wire([3,9,2])==9 and S.max_wire([])==0
def test_min_b(): assert S.min_wire([3,9,2])==2 and S.min_wire([])==0
def test_eq_count(): assert S.count_gate([11,42,22,42],42)==2 and S.count_gate([11,22],42)==0
def test_is_eq(): assert S.is_gate(42,42) is True and S.is_gate(11,42) is False
def test_first(): assert S.first_gate([11,42,22],42)==1 and S.first_gate([11,22],42)==-1
def test_over(): assert S.count_over_wire([3,12,5],10)==1
def test_div(): assert S.gate_per_wire(1000,10)==100 and S.gate_per_wire(1000,0)==0 and S.total_gate_per_wire([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_gate(1024,512) is True and S.has_gate(256,512) is False
    S.circuit_count([1]); assert S.last_call_ordered() is True
