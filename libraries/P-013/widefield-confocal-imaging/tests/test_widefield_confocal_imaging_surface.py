

import widefieldconfocalimagingfield as S
def test_count(): assert S.frame_count([800,600,400])==3
def test_total_widefield(): assert S.total_widefield_intensity([800,600,400])==1800
def test_max_widefield(): assert S.max_widefield_intensity([800,1050,400])==1050 and S.max_widefield_intensity([])==0
def test_min_widefield(): assert S.min_widefield_intensity([800,1050,400])==400 and S.min_widefield_intensity([])==0
def test_total_confocal(): assert S.total_confocal_intensity([900,700,500])==2100
def test_max_confocal(): assert S.max_confocal_intensity([900,1150,500])==1150 and S.max_confocal_intensity([])==0
def test_min_confocal(): assert S.min_confocal_intensity([900,1150,500])==500 and S.min_confocal_intensity([])==0
def test_over_count(): assert S.count_over_intensity([800,1300,400],1000)==1 and S.count_over_intensity([100],1000)==0
def test_is_over(): assert S.is_over_intensity(1300,1000) is True and S.is_over_intensity(1000,1000) is False
def test_first_over(): assert S.first_over_intensity([800,1300],1000)==1 and S.first_over_intensity([800],1000)==-1
def test_contrast_index(): assert S.contrast_index(1100,11)==100 and S.contrast_index(1100,0)==0
def test_total_contrast(): assert S.total_contrast_index([1100,900],[11,9])==200
def test_suppressed_and_ordered():
    assert S.is_suppressed(60,100) is True and S.is_suppressed(160,100) is False
    S.frame_count([1]); assert S.last_call_ordered() is True
