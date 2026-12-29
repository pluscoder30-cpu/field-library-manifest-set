
import pdfplumberfield as S
def test_pages(): assert S.page_count([10,20,30])==3
def test_chars(): assert S.total_chars([10,20,30])==60
def test_max(): assert S.max_chars([10,44,30])==44
def test_words(): assert S.word_total([2,3,5])==10
def test_lines(): assert S.line_total([4,4,4])==12
def test_width(): assert S.bbox_width(5,25)==20
def test_height(): assert S.bbox_height(10,40)==30
def test_area(): assert S.bbox_area(0,10,0,5)==50
def test_table(): assert S.table_cells(3,4)==12
def test_over(): assert S.count_pages_over([10,90,30],50)==1
def test_range(): assert S.char_range([10,44,30])==34 and S.char_range([])==0
def test_empty(): assert S.max_chars([])==0
def test_ordered():
    S.total_chars([1]); assert S.last_call_ordered() is True
