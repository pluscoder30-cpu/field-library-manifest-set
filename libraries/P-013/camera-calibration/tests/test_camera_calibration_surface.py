

import cameracalibrationfield as S
def test_image_count(): assert S.image_count([1,1,0,1])==4
def test_corner_count(): assert S.corner_count(6,9)==54 and S.corner_count(7,7)==49
def test_total_corners(): assert S.total_corners([54,54,48])==156
def test_max_corners(): assert S.max_corners([54,72,48])==72 and S.max_corners([])==0
def test_min_corners(): assert S.min_corners([54,72,48])==48 and S.min_corners([])==0
def test_total_object_points(): assert S.total_object_points([54,54,54])==162
def test_found_count(): assert S.found_count([1,0,1,1])==3 and S.found_count([0,0])==0
def test_total_error(): assert S.total_reprojection_error([120,80,50])==250
def test_max_error(): assert S.max_reprojection_error([120,310,50])==310 and S.max_reprojection_error([])==0
def test_min_error(): assert S.min_reprojection_error([120,310,50])==50 and S.min_reprojection_error([])==0
def test_over_and_first():
    assert S.count_over_error([120,450,50],200)==1
    assert S.first_over_error([120,450],200)==1 and S.first_over_error([120],200)==-1
def test_mean_error(): assert S.mean_error_index(1000,10)==100 and S.mean_error_index(1000,0)==0 and S.total_mean_error([1000,900],[10,9])==200
def test_sufficient_and_ordered():
    assert S.is_sufficient(10) is True and S.is_sufficient(12) is True and S.is_sufficient(9) is False
    S.image_count([1]); assert S.last_call_ordered() is True
