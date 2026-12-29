
import isaaclabfield as S
def test_count(): assert S.env_count([1,1,1,1])==4
def test_total_a(): assert S.total_steps([11,22,33])==66
def test_max_a(): assert S.max_steps([11,55,33])==55 and S.max_steps([])==0
def test_min_a(): assert S.min_steps([11,55,33])==11 and S.min_steps([])==0
def test_total_b(): assert S.total_joints([3,5,2])==10
def test_max_b(): assert S.max_joints([3,9,2])==9 and S.max_joints([])==0
def test_min_b(): assert S.min_joints([3,9,2])==2 and S.min_joints([])==0
def test_eq_count(): assert S.count_step([11,42,22,42],42)==2 and S.count_step([11,22],42)==0
def test_is_eq(): assert S.is_step(42,42) is True and S.is_step(11,42) is False
def test_first(): assert S.first_step([11,42,22],42)==1 and S.first_step([11,22],42)==-1
def test_over(): assert S.count_over_steps([3,12,5],10)==1
def test_div(): assert S.steps_per_episode(1000,10)==100 and S.steps_per_episode(1000,0)==0 and S.total_steps_per_episode([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_joints(1024,512) is True and S.has_joints(256,512) is False
    S.env_count([1]); assert S.last_call_ordered() is True
