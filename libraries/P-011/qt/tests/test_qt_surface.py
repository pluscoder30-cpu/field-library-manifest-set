
import qtfield as Q
E=[[1,10,20,5],[2,10,21,15],[1,11,20,10],[3,12,22,20]]
def test_dispatch(): assert Q.dispatch_count(E)==4 and Q.dispatch_count([])==0
def test_by_type(): assert Q.count_by_type(E,1)==2 and Q.count_by_type(E,9)==0
def test_total_mean(): assert Q.total_payload(E)==50 and Q.mean_payload(E)==12 and Q.mean_payload([])==0
def test_large_small(): assert Q.largest_payload(E)==20 and Q.smallest_payload(E)==5 and Q.smallest_payload([])==0
def test_sorted(): assert Q.sorted_payloads(E)==[5,10,15,20]
def test_has(): assert Q.has_type(E,3) is True and Q.has_type(E,9) is False
def test_receivers(): assert Q.receivers_of_type(E,1)==[20,20]
def test_area(): assert Q.rect_area(6,7)==42
def test_perimeter(): assert Q.rect_perimeter(6,7)==26
def test_dist(): assert Q.point_distance_sq(0,0,3,4)==25
def test_strings(): assert Q.total_string_length(["ab","cdef","g"])==7 and Q.longest_string_length(["ab","cdef","g"])==4 and Q.longest_string_length([])==0
def test_ordered():
    Q.dispatch_count(E); assert Q.last_call_ordered() is True
