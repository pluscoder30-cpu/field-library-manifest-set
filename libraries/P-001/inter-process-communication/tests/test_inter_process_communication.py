
from inter_process_communication import MessageQueue, Pipe, SharedSegment, Channel
def test_queue_fifo():
    q=MessageQueue("a"); [q.send(x) for x in (1,2,3)]; assert [q.recv(),q.recv(),q.recv()]==[1,2,3] and q.empty()
def test_queue_full():
    import pytest; q=MessageQueue("b",maxsize=2); q.send(1); q.send(2)
    with pytest.raises(OverflowError): q.send(3)
def test_queue_empty_recv():
    import pytest; q=MessageQueue("c")
    with pytest.raises(IndexError): q.recv()
def test_pipe_roundtrip_and_close():
    import pytest; p=Pipe(); p.write("x"); assert p.read()=="x"; p.close()
    with pytest.raises(ValueError): p.write("y")
def test_shared_segment_visible_across_attach():
    SharedSegment._registry.clear(); a=SharedSegment("seg1",4); a.write(2,"data")
    b=SharedSegment("seg1",4); assert b.read(2)=="data" and len(b)==4
def test_channel_publish_counts_and_delivers():
    ch=Channel(); q1=MessageQueue("s1"); q2=MessageQueue("s2"); ch.subscribe("t",q1); ch.subscribe("t",q2)
    assert ch.publish("t","hello")==2 and q1.recv()=="hello" and q2.recv()=="hello"
    assert ch.publish("other","z")==0
def test_size():
    q=MessageQueue("d"); q.send(1); assert q.size()==1 and not q.empty()
