
import altinputfield as A
S=[[1,100],[2,300],[1,500],[3,200]]
def test_map(): assert A.map_signal(2)==20 and A.map_signal(9)==0
def test_outputs(): assert A.mapped_outputs(S)==[10,20,10,30]
def test_counts(): assert A.count_mapped(S)==4 and A.count_by_kind(S,1)==2
def test_dwell_total_mean(): assert A.total_dwell(S)==1100 and A.mean_dwell(S)==275 and A.mean_dwell([])==0
def test_passes(): assert A.dwell_passes(300,300) is True and A.dwell_passes(100,300) is False
def test_activated(): assert A.activated_count(S,300)==2
def test_longest(): assert A.longest_dwell(S)==500 and A.longest_dwell([])==0
def test_total_mapped(): assert A.total_mapped(S)==70
def test_ordered():
    A.total_dwell(S); assert A.last_call_ordered() is True
