
import dockerfield as S
def test_container_count(): assert S.container_count([1,3,1,0])==4
def test_running_count(): assert S.running_count([1,3,1,0])==2 and S.running_count([3,0])==0
def test_exited_count(): assert S.exited_count([1,3,3,0])==2
def test_is_running(): assert S.is_running(1) is True and S.is_running(3) is False
def test_first_running(): assert S.first_running_index([3,0,1])==2 and S.first_running_index([3,0])==-1
def test_total_ports(): assert S.total_ports([80,443,22])==545
def test_max_ports(): assert S.max_ports([1,4,2])==4 and S.max_ports([])==0
def test_min_ports(): assert S.min_ports([4,1,2])==1 and S.min_ports([])==0
def test_image_count(): assert S.image_count([100,200,300])==3
def test_total_image_size(): assert S.total_image_size([100,200,300])==600
def test_max_image_size(): assert S.max_image_size([100,450,300])==450 and S.max_image_size([])==0
def test_restart(): assert S.restart_exceeded(6,5) is True and S.restart_exceeded(5,5) is False and S.total_restarts([1,2,3])==6
def test_ordered():
    S.container_count([1]); assert S.last_call_ordered() is True
