

import modelcheckingfield as S
ADJ=[[1,2],[3],[3],[]]
def test_states(): assert S.state_count(ADJ)==4
def test_transitions(): assert S.transition_count(ADJ)==4
def test_reachable(): assert S.reachable_count(ADJ,0)==4 and S.reachable_count(ADJ,3)==1 and S.reachable_count(ADJ,2)==2
def test_is_reachable(): assert S.is_reachable(ADJ,0,3) is True and S.is_reachable(ADJ,3,0) is False
def test_dead(): assert S.dead_end_count(ADJ)==1
def test_first_dead(): assert S.first_dead_end(ADJ)==3 and S.first_dead_end([[1],[0]])==-1
def test_max_deg(): assert S.max_out_degree(ADJ)==2 and S.max_out_degree([])==0
def test_min_deg(): assert S.min_out_degree(ADJ)==0
def test_self_loops(): assert S.self_loop_count([[0,1],[1]])==2 and S.self_loop_count(ADJ)==0
def test_has_self(): assert S.has_self_loop([[0,1],[2],[2]],2) is True and S.has_self_loop(ADJ,1) is False
def test_cycle(): assert S.reachable_count([[1],[0,2],[]],0)==3
def test_empty(): assert S.state_count([])==0 and S.transition_count([])==0
def test_ordered():
    S.state_count(ADJ); assert S.last_call_ordered() is True
