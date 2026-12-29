import interprocessfield as I
def test_create_open_remove():
 s=I.create_segment("seg1",1024); assert I.segment_exists("seg1") and I.open_segment("seg1") is s; assert I.remove_segment("seg1") and not I.segment_exists("seg1")
def test_segment_size_free():
 s=I.create_segment("s2",512); assert s.size()==512 and s.free_memory()==512
def test_allocate_offsets():
 s=I.create_segment("s3",512); assert s.allocate("a",64)==0 and s.allocate("b",32)==64 and s.offset_of("b")==64 and s.free_memory()==416
def test_deallocate():
 s=I.create_segment("s4",512); s.allocate("a",64); s.deallocate("a"); assert s.allocated_count()==0 and s.free_memory()==512
def test_segment_exhausted():
 s=I.create_segment("s5",32)
 try: s.allocate("big",64); assert False
 except MemoryError: pass
def test_named_construct_find():
 s=I.create_segment("s6",256); s.construct("counter",41); assert s.find("counter")==41 and s.named_count()==1
def test_named_destroy():
 s=I.create_segment("s7",256); s.construct("x",1); assert s.destroy("x"); assert s.find("x") is None
def test_queue_send_receive():
 q=I.MessageQueue(4); q.send("hello"); assert q.size()==1 and q.receive()=="hello" and q.size()==0
def test_queue_priority():
 q=I.MessageQueue(4); q.send("low",priority=1); q.send("high",priority=9); assert q.receive()=="high"
def test_queue_empty_receive():
 q=I.MessageQueue(2); assert q.receive() is None and q.capacity()==2
def test_queue_full():
 q=I.MessageQueue(1); q.send("a")
 try: q.send("b"); assert False
 except MemoryError: pass
