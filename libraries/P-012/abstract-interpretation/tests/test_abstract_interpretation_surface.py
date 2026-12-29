

import abstractinterpretationfield as S
def test_width(): assert S.interval_width(2,9)==7
def test_join(): assert S.join_lo(3,1)==1 and S.join_hi(4,9)==9
def test_join_width(): assert S.join_width(3,4,1,9)==8
def test_contains(): assert S.contains(1,5,3) is True and S.contains(1,5,6) is False and S.contains(1,5,1) is True
def test_overlaps(): assert S.overlaps(1,5,4,9) is True and S.overlaps(1,3,5,9) is False
def test_bottom(): assert S.is_bottom(6,5) is True and S.is_bottom(5,5) is False
def test_meet(): assert S.meet_lo(1,4)==4 and S.meet_hi(9,6)==6
def test_meet_bottom(): assert S.meet_is_bottom(1,3,5,9) is True and S.meet_is_bottom(1,9,5,12) is False
def test_widen(): assert S.widen_hi(100,50)==9999 and S.widen_hi(40,50)==40
def test_total_width(): assert S.total_width([3,4,5])==12
def test_max_width(): assert S.max_width([3,9,4])==9 and S.max_width([])==0
def test_count_within(): assert S.count_within([1,5,9,3],2,6)==2 and S.first_outside([1,5,9],2,6)==0 and S.first_outside([3,4],2,6)==-1
def test_ordered():
    S.interval_width(1,2); assert S.last_call_ordered() is True
