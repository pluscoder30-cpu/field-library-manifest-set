

import mutationenginesfield as S
def test_flip(): assert S.flip_byte([0,10,255],1)==[0,245,255]
def test_inc(): assert S.increment_byte([250,1],0,10)==[255,1] and S.increment_byte([1,2],1,3)==[1,5]
def test_dec(): assert S.decrement_byte([3,9],0,10)==[0,9] and S.decrement_byte([3,9],1,4)==[3,5]
def test_splice(): assert S.splice([1,2,3],[9,8,7],1)==[1,8,7]
def test_changed(): assert S.changed_count([1,2,3],[1,9,3])==1
def test_is_changed(): assert S.is_changed([1,2],[1,3]) is True and S.is_changed([1,2],[1,2]) is False
def test_first_change(): assert S.first_change([1,2,3],[1,9,3])==1 and S.first_change([1,2],[1,2])==-1
def test_total(): assert S.total_bytes([1,2,3])==6
def test_max(): assert S.max_byte([3,9,4])==9 and S.max_byte([])==0
def test_min(): assert S.min_byte([3,9,4])==3 and S.min_byte([])==0
def test_count(): assert S.byte_count([5,5,5])==3
def test_corpus(): assert S.corpus_bytes([[1,2],[3,4,5]])==5
def test_ordered():
    S.byte_count([1]); assert S.last_call_ordered() is True
