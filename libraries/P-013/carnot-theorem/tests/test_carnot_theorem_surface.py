

import carnottheoremfield as S
def test_count(): assert S.cycle_count([1000,2000,1500])==3
def test_total_heat(): assert S.total_heat_in([1000,2000,1500])==4500
def test_max_heat(): assert S.max_heat_in([1000,2100,1500])==2100 and S.max_heat_in([])==0
def test_min_heat(): assert S.min_heat_in([1000,2100,1500])==1000 and S.min_heat_in([])==0
def test_total_work(): assert S.total_work_out([400,600,500])==1500
def test_max_work(): assert S.max_work_out([400,650,500])==650 and S.max_work_out([])==0
def test_min_work(): assert S.min_work_out([400,650,500])==400 and S.min_work_out([])==0
def test_over_count(): assert S.count_over_temperature([600,900,400],800)==1 and S.count_over_temperature([300],800)==0
def test_is_over(): assert S.is_over_temperature(900,800) is True and S.is_over_temperature(800,800) is False
def test_first_over(): assert S.first_over_temperature([600,900],800)==1 and S.first_over_temperature([600],800)==-1
def test_efficiency(): assert S.efficiency_index(600,300)==500 and S.efficiency_index(0,0)==0
def test_total_efficiency(): assert S.total_efficiency_index([600,500],[300,250])==1000
def test_exceeded_and_ordered():
    assert S.is_carnot_exceeded(600,600,300) is True and S.is_carnot_exceeded(500,600,300) is False
    S.cycle_count([1]); assert S.last_call_ordered() is True
