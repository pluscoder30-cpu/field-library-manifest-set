import opensslfield as S
def test_count(): assert S.digest_count([1,1,1,1])==4
def test_total_a(): assert S.total_digest([11,22,33])==66
def test_max_a(): assert S.max_digest([11,55,33])==55 and S.max_digest([])==0
def test_min_a(): assert S.min_digest([11,55,33])==11 and S.min_digest([])==0
def test_total_b(): assert S.total_cipherblock([3,5,2])==10
def test_max_b(): assert S.max_cipherblock([3,9,2])==9 and S.max_cipherblock([])==0
def test_min_b(): assert S.min_cipherblock([3,9,2])==2 and S.min_cipherblock([])==0
def test_eq_count(): assert S.count_digest([11,42,22,42],42)==2 and S.count_digest([11,22],42)==0
def test_is_eq(): assert S.is_digest(42,42) is True and S.is_digest(11,42) is False
def test_first(): assert S.first_digest([11,42,22],42)==1 and S.first_digest([11,22],42)==-1
def test_over(): assert S.count_over_cipherblock([3,12,5],10)==1
def test_div(): assert S.digests_per_expression(1000,10)==100 and S.digests_per_expression(1000,0)==0 and S.total_digests_per_expression([1000,900],[10,9])==200
def test_judge_and_ordered():
    assert S.has_digest(1024,512) is True and S.has_digest(256,512) is False
    S.digest_count([1]); assert S.last_call_ordered() is True
