import pyvisapyfield as S
def test_count(): assert S.resource_count([1,1,1,1])==4
def test_total_a(): assert S.total_read([11,22,33])==66
def test_max_a(): assert S.max_read([11,55,33])==55 and S.max_read([])==0
def test_min_a(): assert S.min_read([11,55,33])==11 and S.min_read([])==0
def test_total_b(): assert S.total_written([3,5,2])==10
def test_max_b(): assert S.max_written([3,9,2])==9 and S.max_written([])==0
def test_min_b(): assert S.min_written([3,9,2])==2 and S.min_written([])==0
def test_eq_count(): assert S.count_status([11,42,22,42],42)==2 and S.count_status([11,22],42)==0
def test_is_eq(): assert S.is_status(42,42) is True and S.is_status(11,42) is False
def test_first(): assert S.first_status([11,42,22],42)==1 and S.first_status([11,22],42)==-1
def test_over(): assert S.count_over_buffer([3,12,5],10)==1
def test_div(): assert S.bytes_per_read(1000,10)==100 and S.bytes_per_read(1000,0)==0 and S.total_bytes_per_read([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_data(1024,512) is True and S.has_data(256,512) is False
    S.resource_count([1]); assert S.last_call_ordered() is True
