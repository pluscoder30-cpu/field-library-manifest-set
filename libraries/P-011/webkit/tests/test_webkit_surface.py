
import webkitfield as S
def test_dom(): assert S.dom_total([5,7,3])==15
def test_pages(): assert S.page_count([1,1,1])==3 and S.page_count([])==0
def test_resource(): assert S.resource_total([10,20])==30
def test_max_resource(): assert S.max_resource([4,11,6])==11
def test_min_resource(): assert S.min_resource([4,11,6])==4
def test_area(): assert S.layout_area(6,7)==42
def test_perimeter(): assert S.layout_perimeter(6,7)==26
def test_frames(): assert S.frame_count([9,9])==2
def test_images(): assert S.image_total([3,4,5])==12
def test_ordered_fn(): assert S.is_ordered([1,3,3]) is True and S.is_ordered([2,1]) is False
def test_count_over(): assert S.count_over([1,8,9,2],5)==2
def test_empty(): assert S.max_resource([])==0 and S.min_resource([])==0
def test_ordered():
    S.dom_total([1]); assert S.last_call_ordered() is True
