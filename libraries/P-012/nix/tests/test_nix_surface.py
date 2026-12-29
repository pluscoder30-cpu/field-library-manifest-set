
import nixfield as S
def test_derivation_count(): assert S.derivation_count([2,1,3])==3
def test_total_outputs(): assert S.total_outputs([2,1,3])==6
def test_max_outputs(): assert S.max_outputs([2,5,3])==5 and S.max_outputs([])==0
def test_closure_count(): assert S.closure_count([10,20,30,40])==4
def test_closure_total(): assert S.closure_total([10,20,30])==60
def test_largest_closure(): assert S.largest_closure([10,45,30])==45 and S.largest_closure([])==0
def test_smallest_closure(): assert S.smallest_closure([10,45,30])==10 and S.smallest_closure([])==0
def test_build_steps(): assert S.build_step_total([3,4,5])==12 and S.build_step_count([3,4,5])==3
def test_failed_count(): assert S.failed_count([0,1,0,1])==2 and S.failed_count([0,0])==0
def test_is_failed(): assert S.is_failed(1) is True and S.is_failed(0) is False
def test_first_failure(): assert S.first_failure_index([0,0,1])==2 and S.first_failure_index([0,0])==-1
def test_closure_exceeds(): assert S.closure_exceeds([10,20],25) is True and S.closure_exceeds([10,20],30) is False
def test_ordered():
    S.derivation_count([1]); assert S.last_call_ordered() is True
