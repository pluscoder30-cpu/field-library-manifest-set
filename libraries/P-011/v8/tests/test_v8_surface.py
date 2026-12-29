
import v8field as S
def test_total_heap(): assert S.total_heap([10,20,30])==60
def test_heap_count(): assert S.heap_count([1,2,3,4])==4 and S.heap_count([])==0
def test_max_heap(): assert S.max_heap([3,9,4])==9
def test_min_heap(): assert S.min_heap([3,9,4])==3
def test_heap_range(): assert S.heap_range([3,9,4])==6 and S.heap_range([])==0
def test_count_above(): assert S.count_above([1,5,9,5],5)==1
def test_code_total(): assert S.code_total([100,250,50])==400
def test_largest_code(): assert S.largest_code([100,250,50])==250
def test_is_ordered(): assert S.is_ordered([1,2,2,7]) is True and S.is_ordered([3,1]) is False
def test_sum_first(): assert S.sum_first([1,2,3,4],2)==3
def test_context_total(): assert S.context_total([2,3])==5
def test_empty_max(): assert S.max_heap([])==0 and S.largest_code([])==0
def test_ordered():
    S.total_heap([1]); assert S.last_call_ordered() is True
