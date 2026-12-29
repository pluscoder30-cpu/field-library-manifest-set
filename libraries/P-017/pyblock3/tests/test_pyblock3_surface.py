
import pyblock3field as S
def test_count(): assert S.tensor_count([1,1,1,1])==4
def test_total_a(): assert S.total_bond_dim([11,22,33])==66
def test_max_a(): assert S.max_bond_dim([11,55,33])==55 and S.max_bond_dim([])==0
def test_min_a(): assert S.min_bond_dim([11,55,33])==11 and S.min_bond_dim([])==0
def test_total_b(): assert S.total_blocks([3,5,2])==10
def test_max_b(): assert S.max_blocks([3,9,2])==9 and S.max_blocks([])==0
def test_min_b(): assert S.min_blocks([3,9,2])==2 and S.min_blocks([])==0
def test_eq_count(): assert S.count_bond([11,42,22,42],42)==2 and S.count_bond([11,22],42)==0
def test_is_eq(): assert S.is_bond(42,42) is True and S.is_bond(11,42) is False
def test_first(): assert S.first_bond([11,42,22],42)==1 and S.first_bond([11,22],42)==-1
def test_over(): assert S.count_over_blocks([3,12,5],10)==1
def test_div(): assert S.bond_per_block(1000,10)==100 and S.bond_per_block(1000,0)==0 and S.total_bond_per_block([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_blocks(1024,512) is True and S.has_blocks(256,512) is False
    S.tensor_count([1]); assert S.last_call_ordered() is True
