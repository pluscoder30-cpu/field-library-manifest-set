
import holevoboundfield as S

def test_size(): assert S.ensemble_size([500,300,200])==3
def test_total_p(): assert S.total_probability([500,300,200])==1000
def test_max_p(): assert S.max_probability([500,300,200])==500 and S.max_probability([])==0
def test_min_p(): assert S.min_probability([500,300,200])==200 and S.min_probability([])==0
def test_chi(): assert S.holevo_quantity([400,300,100])==800
def test_max_term(): assert S.max_holevo_term([400,300,100])==400 and S.max_holevo_term([])==0
def test_accessible(): assert S.accessible_total([200,150,50])==400
def test_margin(): assert S.bound_margin(800,400)==400
def test_within(): assert S.is_within_bound(400,800) is True and S.is_within_bound(900,800) is False
def test_over(): assert S.count_states_over([500,300,200],250)==2 and S.first_state_over([500,300,200],250)==0
def test_first_over_none(): assert S.first_state_over([100,200],250)==-1
def test_pdiff_and_states(): assert S.probability_difference(500,200)==300 and S.total_state_count([2,3,4])==9
def test_norm_and_ordered():
    assert S.is_normalized([500,500]) is True and S.is_normalized([500,400]) is False
    S.ensemble_size([1]); assert S.last_call_ordered() is True
