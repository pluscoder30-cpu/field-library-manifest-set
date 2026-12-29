

import cucollectionsfield as S
def test_count(): assert S.bucket_count([1,1,1,1])==4
def test_total_keys(): assert S.total_key_code([11,22,33])==66
def test_max_key(): assert S.max_key_code([11,55,33])==55 and S.max_key_code([])==0
def test_min_key(): assert S.min_key_code([11,55,33])==11 and S.min_key_code([])==0
def test_total_probes(): assert S.total_probe_count([3,5,2])==10
def test_max_probe(): assert S.max_probe_count([3,9,2])==9 and S.max_probe_count([])==0
def test_min_probe(): assert S.min_probe_count([3,9,2])==2 and S.min_probe_count([])==0
def test_key_count(): assert S.count_key([11,42,22,42],42)==2 and S.count_key([11,22],42)==0
def test_is_key(): assert S.is_key(42,42) is True and S.is_key(11,42) is False
def test_first_key(): assert S.first_key([11,42,22],42)==1 and S.first_key([11,22],42)==-1
def test_over_probe(): assert S.count_over_probe([3,12,5],10)==1
def test_slot_index(): assert S.slot_index(1000,10)==100 and S.slot_index(1000,0)==0 and S.total_slot_index([1000,900],[10,9])==200
def test_capacity_and_ordered():
    assert S.has_capacity(1024,512) is True and S.has_capacity(256,512) is False
    S.bucket_count([1]); assert S.last_call_ordered() is True
