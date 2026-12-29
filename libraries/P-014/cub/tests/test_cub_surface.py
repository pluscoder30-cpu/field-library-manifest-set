

import cubfield as S
def test_count(): assert S.element_count([5,5,5,5])==4
def test_total_value(): assert S.total_value([10,20,30])==60
def test_max_value(): assert S.max_value([10,50,30])==50 and S.max_value([])==0
def test_min_value(): assert S.min_value([10,50,30])==10 and S.min_value([])==0
def test_total_bins(): assert S.total_bin_count([4,8,4])==16
def test_max_bin(): assert S.max_bin_count([4,12,4])==12 and S.max_bin_count([])==0
def test_min_bin(): assert S.min_bin_count([4,12,4])==4 and S.min_bin_count([])==0
def test_value_count(): assert S.count_value([10,77,20,77],77)==2 and S.count_value([10,20],77)==0
def test_is_value(): assert S.is_value(77,77) is True and S.is_value(10,77) is False
def test_first_value(): assert S.first_value([10,77,20],77)==1 and S.first_value([10,20],77)==-1
def test_over_value(): assert S.count_over_value([10,90,20],50)==1
def test_block_index(): assert S.block_index(1024,8)==128 and S.block_index(1024,0)==0 and S.total_block_index([1024,768],[8,8])==224
def test_full_block_and_ordered():
    assert S.is_full_block(256,256) is True and S.is_full_block(128,256) is False
    S.element_count([1]); assert S.last_call_ordered() is True
