

import aberrationcorrectedmicroscopyfield as S
def test_count(): assert S.field_count([120,80,40])==3
def test_total_aberration(): assert S.total_aberration([120,80,40])==240
def test_max_aberration(): assert S.max_aberration([120,260,40])==260 and S.max_aberration([])==0
def test_min_aberration(): assert S.min_aberration([120,260,40])==40 and S.min_aberration([])==0
def test_total_resolution(): assert S.total_resolution([50,70,30])==150
def test_max_resolution(): assert S.max_resolution([50,85,30])==85 and S.max_resolution([])==0
def test_min_resolution(): assert S.min_resolution([50,85,30])==30 and S.min_resolution([])==0
def test_over_count(): assert S.count_over_aberration([120,340,40],200)==1 and S.count_over_aberration([10],200)==0
def test_is_over(): assert S.is_over_aberration(340,200) is True and S.is_over_aberration(200,200) is False
def test_first_over(): assert S.first_over_aberration([120,340],200)==1 and S.first_over_aberration([120],200)==-1
def test_resolution_index(): assert S.resolution_index(900,9)==100 and S.resolution_index(900,0)==0
def test_total_resolution_index(): assert S.total_resolution_index([900,800],[9,8])==200
def test_corrected_and_ordered():
    assert S.is_corrected(80,100) is True and S.is_corrected(150,100) is False
    S.field_count([1]); assert S.last_call_ordered() is True
