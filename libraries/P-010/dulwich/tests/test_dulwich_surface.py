import dulwichfield as D
OBJS=[{"name":"a.txt","type":"blob","size":10},{"name":"tree1","type":"tree","size":30},{"name":"c1","type":"commit","size":20},{"name":"b.txt","type":"blob","size":40}]
def test_id_deterministic(): assert D.object_id("a.txt","blob",10)==D.object_id("a.txt","blob",10)
def test_id_len_and_diff(): assert len(D.object_id("a.txt","blob",10))==40 and D.object_id("a.txt","blob",10)!=D.object_id("b.txt","blob",10)
def test_count(): assert D.count_objects(OBJS)==4 and D.count_objects([])==0
def test_count_by_type(): assert D.count_by_type(OBJS,"blob")==2 and D.count_by_type(OBJS,"tree")==1
def test_total(): assert D.total_size(OBJS)==100
def test_mean(): assert D.mean_size(OBJS)==25.0 and D.mean_size([])==0.0
def test_largest_smallest(): assert D.largest_size(OBJS)==40 and D.smallest_size(OBJS)==10 and D.smallest_size([])==0
def test_has(): assert D.has_object(OBJS,"c1") is True and D.has_object(OBJS,"zz") is False
def test_names_of_type(): assert D.names_of_type(OBJS,"blob")==["a.txt","b.txt"]
def test_verify_total(): assert D.verify_total_size(OBJS,100) is True and D.verify_total_size(OBJS,99) is False
def test_sorted_sizes(): assert D.sorted_sizes(OBJS)==[10,20,30,40]
def test_log_count(): assert D.log_count(OBJS)==1
def test_ordered():
    D.count_objects(OBJS); assert D.last_call_ordered() is True
