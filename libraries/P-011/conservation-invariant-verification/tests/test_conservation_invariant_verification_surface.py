
import conservationfield as S
def test_before(): assert S.total_before([1,2,3])==6
def test_after(): assert S.total_after([2,2,2])==6
def test_drift(): assert S.drift([1,2,3],[2,2,5])==3
def test_component(): assert S.component_drift([1,2,3],[2,2,5])==2
def test_conserved(): assert S.is_conserved([1,2],[1,3],1) is True and S.is_conserved([1,2],[1,9],1) is False
def test_violations(): assert S.count_violations([1,2,3],[2,2,9],1)==1
def test_invariant(): assert S.invariant_sum([4,5])==9
def test_max_total(): assert S.max_total([1,2],[10])==10
def test_drift_zero(): assert S.drift([5],[5])==0
def test_component_empty(): assert S.component_drift([],[])==0
def test_conserved_exact(): assert S.is_conserved([3],[3],0) is True
def test_violations_none(): assert S.count_violations([1],[1],0)==0
def test_ordered():
    S.invariant_sum([1]); assert S.last_call_ordered() is True
