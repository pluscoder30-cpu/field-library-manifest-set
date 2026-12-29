
import pymupdfield as S
def test_pages(): assert S.page_count([1,2,3,4])==4
def test_area(): assert S.rect_area(10,20)==200
def test_total_area(): assert S.total_area([(10,20),(5,5)])==225
def test_largest(): assert S.largest_page_area([(10,20),(5,5)])==200 and S.largest_page_area([])==0
def test_blocks(): assert S.block_total([3,4,5])==12
def test_words(): assert S.word_total([10,20])==30
def test_meta(): assert S.metadata_total([7,8])==15
def test_max_width(): assert S.max_width([(10,20),(30,5)])==30
def test_over(): assert S.count_pages_over([(10,20),(5,5)],100)==1
def test_height(): assert S.total_height([(10,20),(5,5)])==25
def test_empty_width(): assert S.max_width([])==0
def test_area2(): assert S.rect_area(3,3)==9
def test_ordered():
    S.page_count([1]); assert S.last_call_ordered() is True
