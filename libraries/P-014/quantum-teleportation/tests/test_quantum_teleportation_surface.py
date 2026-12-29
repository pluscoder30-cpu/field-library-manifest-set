

import quantumteleportationfield as S
def test_count(): assert S.qubit_count([1,2,3])==3
def test_total_pairs(): assert S.total_bell_pairs([2,4,6])==12
def test_max_pairs(): assert S.max_bell_pairs([2,9,4])==9 and S.max_bell_pairs([])==0
def test_min_pairs(): assert S.min_bell_pairs([2,9,4])==2 and S.min_bell_pairs([])==0
def test_total_bits(): assert S.total_classical_bits([2,2,4])==8
def test_max_bits(): assert S.max_classical_bits([2,6,4])==6 and S.max_classical_bits([])==0
def test_min_bits(): assert S.min_classical_bits([2,6,4])==2 and S.min_classical_bits([])==0
def test_outcome_count(): assert S.count_measurement_outcome([0,3,1,3],3)==2 and S.count_measurement_outcome([0,1],3)==0
def test_is_outcome(): assert S.is_measurement_outcome(3,3) is True and S.is_measurement_outcome(1,3) is False
def test_first_outcome(): assert S.first_measurement_outcome([0,3,1],3)==1 and S.first_measurement_outcome([0,1],3)==-1
def test_over_fidelity(): assert S.count_over_fidelity([900,990,500],950)==1
def test_message_index(): assert S.message_index(200,2)==100 and S.message_index(200,0)==0 and S.total_message_index([200,180],[2,2])==190
def test_teleported_and_ordered():
    assert S.is_teleported(990,900) is True and S.is_teleported(500,900) is False
    S.qubit_count([1]); assert S.last_call_ordered() is True
