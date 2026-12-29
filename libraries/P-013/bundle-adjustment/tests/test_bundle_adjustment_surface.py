

import bundleadjustmentfield as S
def test_count(): assert S.observation_count([120,80,50])==3
def test_total_error(): assert S.total_reprojection_error([120,80,50])==250
def test_max_error(): assert S.max_reprojection_error([120,310,50])==310 and S.max_reprojection_error([])==0
def test_min_error(): assert S.min_reprojection_error([120,310,50])==50 and S.min_reprojection_error([])==0
def test_total_points(): assert S.total_point_count([40,60,20])==120
def test_max_points(): assert S.max_point_count([40,75,20])==75 and S.max_point_count([])==0
def test_min_points(): assert S.min_point_count([40,75,20])==20 and S.min_point_count([])==0
def test_over_count(): assert S.count_over_error([120,450,50],200)==1 and S.count_over_error([10],200)==0
def test_is_over(): assert S.is_over_error(450,200) is True and S.is_over_error(200,200) is False
def test_first_over(): assert S.first_over_error([120,450],200)==1 and S.first_over_error([120],200)==-1
def test_mean_index(): assert S.mean_error_index(1000,10)==100 and S.mean_error_index(1000,0)==0
def test_total_mean(): assert S.total_mean_error_index([1000,900],[10,9])==200
def test_converged_and_ordered():
    assert S.is_converged(80,100) is True and S.is_converged(150,100) is False
    S.observation_count([1]); assert S.last_call_ordered() is True
