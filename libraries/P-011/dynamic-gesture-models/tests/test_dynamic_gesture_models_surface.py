
import dynamicgesturemodelsfield as S
SEQ=[[0,0],[3,4],[6,4],[6,8]]
TPL=[[[0,0],[3,4],[6,4],[6,8]],[[0,0],[0,5],[0,10]]]
def test_len(): assert S.sequence_length(SEQ)==4
def test_path(): assert S.path_length(SEQ)==14
def test_disp(): assert S.displacement(SEQ)==[6,8]
def test_disp_empty(): assert S.displacement([])==[0,0]
def test_bbox(): assert S.bounding_box(SEQ)==[0,0,6,8]
def test_centroid(): assert S.centroid(SEQ)==[3,4]
def test_changes(): assert S.direction_changes(SEQ)==2
def test_features(): assert S.trajectory_features(SEQ)==[4,14,6,8,2]
def test_dist_self(): assert S.template_distance(SEQ,TPL[0])==0
def test_dist_other(): assert S.template_distance(SEQ,TPL[1])==20
def test_classify(): assert S.classify_gesture(SEQ,TPL)==0
def test_classify2(): assert S.classify_gesture(TPL[1],TPL)==1
def test_axis(): assert S.dominant_axis(SEQ)==1
def test_axis_x(): assert S.dominant_axis([[0,0],[9,1]])==0
def test_moving(): assert S.is_moving(SEQ,1) is True and S.is_moving([[1,1]],5) is False
def test_ordered():
    S.path_length(SEQ); assert S.last_call_ordered() is True
