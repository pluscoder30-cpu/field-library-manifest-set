
import sdleventfield as S
def setup_function(): S.clear_queue()
def test_push_poll():
    S.push_event(10); S.push_event(20); assert S.queue_size()==2 and S.poll_event()==10 and S.queue_snapshot()==[20]
def test_poll_empty(): assert S.poll_event()==-1 and S.queue_size()==0
def test_snapshot_order():
    for c in [5,3,8]: S.push_event(c)
    assert S.queue_snapshot()==[5,3,8]
def test_enqueue_all(): assert S.enqueue_all([1,2,3])==[1,2,3]
def test_dequeue(): assert S.dequeue_first([7,9])==7 and S.dequeue_first([])==-1
def test_count_by_type(): assert S.count_by_type([1,2,1,1],1)==3
def test_total(): assert S.total_codes([1,2,3])==6
def test_ordered_fn(): assert S.is_ordered([1,2,2,5]) is True and S.is_ordered([3,1]) is False
def test_ordered():
    S.enqueue_all([1]); assert S.last_call_ordered() is True
