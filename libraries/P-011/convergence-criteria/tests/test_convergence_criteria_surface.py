
import convergencefield as S
def test_final(): assert S.final_difference([8,4,2])==2 and S.final_difference([])==0
def test_max(): assert S.max_difference([8,4,2])==8
def test_below(): assert S.count_below([8,4,2,1],2)==2
def test_converged(): assert S.is_converged([8,4,2],2) is True and S.is_converged([8,4,3],2) is False
def test_steps(): assert S.steps_to_tolerance([8,4,2,1],2)==2 and S.steps_to_tolerance([8,4],1)==-1
def test_total(): assert S.total_difference([8,4,2])==14
def test_monotone(): assert S.is_monotone_decreasing([8,4,4,1]) is True and S.is_monotone_decreasing([1,5]) is False
def test_first(): assert S.first_difference([8,4])==8 and S.first_difference([])==0
def test_max_empty(): assert S.max_difference([])==0
def test_below_none(): assert S.count_below([9,9],1)==0
def test_converged_empty(): assert S.is_converged([],0) is True
def test_steps_first(): assert S.steps_to_tolerance([1,9],1)==0
def test_ordered():
    S.total_difference([1]); assert S.last_call_ordered() is True
