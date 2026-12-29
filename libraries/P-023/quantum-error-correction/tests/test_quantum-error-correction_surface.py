import qecfield as S
def test_count(): assert S.syndrome_count([1,1,1,1])==4
def test_total_a(): assert S.total_syndrome([11,22,33])==66
def test_max_a(): assert S.max_syndrome([11,55,33])==55 and S.max_syndrome([])==0
def test_min_a(): assert S.min_syndrome([11,55,33])==11 and S.min_syndrome([])==0
def test_total_b(): assert S.total_qubit([3,5,2])==10
def test_max_b(): assert S.max_qubit([3,9,2])==9 and S.max_qubit([])==0
def test_min_b(): assert S.min_qubit([3,9,2])==2 and S.min_qubit([])==0
def test_eq_count(): assert S.count_syndrome([11,42,22,42],42)==2 and S.count_syndrome([11,22],42)==0
def test_is_eq(): assert S.is_syndrome(42,42) is True and S.is_syndrome(11,42) is False
def test_first(): assert S.first_syndrome([11,42,22],42)==1 and S.first_syndrome([11,22],42)==-1
def test_over(): assert S.count_over_qubit([3,12,5],10)==1
def test_div(): assert S.syndromes_per_qubit(1000,10)==100 and S.syndromes_per_qubit(1000,0)==0 and S.total_syndromes_per_qubit([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_syndrome(1024,512) is True and S.has_syndrome(256,512) is False
    S.syndrome_count([1]); assert S.last_call_ordered() is True
