import ispcfield as s
def test_count(): assert s.program_count()==8
def test_add(): assert s.varying_add([1,2,3],[10,20,30])==[11.0,22.0,33.0] or s.varying_add([1,2,3],[10,20,30])==[11,22,33]
def test_mul(): assert s.varying_mul([2,3],[4,5])==[8,15] or s.varying_mul([2,3],[4,5])==[8.0,15.0]
def test_sqrt(): assert s.varying_sqrt([9.0,16.0])==[3.0,4.0]
def test_select(): assert s.varying_select([True,False],[1,2],[9,8])==[1,8]
def test_reduce(): assert s.reduce_add([1.0,2.0,3.0])==6.0
def test_foreach(): assert s.foreach_map(lambda x: x*2,[1,2,3])==[2,4,6]
def test_launch(): assert s.launch()=={"gang":8,"lanes":[0,1,2,3,4,5,6,7]}
def test_broadcast(): assert s.uniform_broadcast(5,3)==[5,5,5]
