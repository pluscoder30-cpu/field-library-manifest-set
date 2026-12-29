
import sourcecodingratefloorfield as S
def test_entropy_fair_coin(): assert abs(S.entropy_from_probs([0.5,0.5])-1.0)<1e-12
def test_entropy_certain(): assert abs(S.entropy_from_probs([1.0])-0.0)<1e-12
def test_entropy_uniform4(): assert abs(S.entropy_from_probs([0.25]*4)-2.0)<1e-12
def test_entropy_counts(): assert abs(S.entropy_from_counts([1,1])-1.0)<1e-12
def test_entropy_text(): assert abs(S.entropy_of_text("ab")-1.0)<1e-12
def test_entropy_text_skewed(): assert 0 < S.entropy_of_text("aaab") < 1.0
def test_average_length(): assert S.average_code_length([0.5,0.5],[1,1])==1.0
def test_kraft(): assert S.kraft_sum([1,1])==1.0
def test_kraft_prefix(): assert abs(S.kraft_sum([1,2,3,3])-1.0)<1e-12
def test_redundancy_zero_optimal(): assert abs(S.redundancy([0.5,0.5],[1,1]))<1e-12
def test_floor_holds(): assert S.floor_holds([0.5,0.5],[1,1]) is True
def test_floor_violated_detected(): assert S.floor_holds([0.5,0.5],[0,0]) is False
def test_symbol_count(): assert S.symbol_count("hello")==5
def test_ordered():
    S.entropy_from_probs([0.5,0.5]); assert S.last_call_ordered() is True
