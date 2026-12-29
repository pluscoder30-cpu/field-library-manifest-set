

import cutlassfield as S
def test_count(): assert S.problem_count([1,1,1])==3
def test_total_m(): assert S.total_m_dim([128,256,64])==448
def test_max_m(): assert S.max_m_dim([128,512,64])==512 and S.max_m_dim([])==0
def test_min_m(): assert S.min_m_dim([128,512,64])==64 and S.min_m_dim([])==0
def test_total_n(): assert S.total_n_dim([128,128,256])==512
def test_max_n(): assert S.max_n_dim([128,384,256])==384 and S.max_n_dim([])==0
def test_min_n(): assert S.min_n_dim([128,384,256])==128 and S.min_n_dim([])==0
def test_k_count(): assert S.count_k_dim([64,32,64,16],64)==2 and S.count_k_dim([32,16],64)==0
def test_is_k(): assert S.is_k_dim(64,64) is True and S.is_k_dim(32,64) is False
def test_first_k(): assert S.first_k_dim([32,64,16],64)==1 and S.first_k_dim([32,16],64)==-1
def test_over_k(): assert S.count_over_k([64,256,32],128)==1
def test_tile_index(): assert S.tile_index(2048,16)==128 and S.tile_index(2048,0)==0 and S.total_tile_index([2048,1024],[16,16])==192
def test_sized_and_ordered():
    assert S.is_gemm_sized(4096,1024) is True and S.is_gemm_sized(512,1024) is False
    S.problem_count([1]); assert S.last_call_ordered() is True
