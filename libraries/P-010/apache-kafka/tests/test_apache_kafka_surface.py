
import kafkafield as K
def test_partition(): assert K.partition_of(17,5)==2
def test_assign(): assert K.assign_partitions([0,5,7,10],5)==[0,0,2,0]
def test_offsets(): assert K.append_offsets(4)==[0,1,2,3]
def test_next_offset(): assert K.next_offset(4)==4
def test_lags(): assert K.partition_lags([10,20],[7,20])==[3,0]
def test_total_lag(): assert K.total_lag([10,20,30],[7,18,30])==5
def test_max_lag(): assert K.max_lag([10,20],[7,11])==9
def test_caught_up_true(): assert K.is_caught_up([10,20],[10,25]) is True
def test_caught_up_false(): assert K.is_caught_up([10,20],[9,20]) is False
def test_lag_ranking(): assert K.lag_ranking([10,20,30],[9,10,29])==[1,0,2]
def test_clamp(): assert K.clamp_offset(50,0,40)==40 and K.clamp_offset(-3,0,40)==0 and K.clamp_offset(12,0,40)==12
def test_record_count(): assert K.record_count([4,5,6])==15
def test_span(): assert K.offset_span(7,19)==12
def test_ordered():
    K.total_lag([1],[0]); assert K.last_call_ordered() is True
