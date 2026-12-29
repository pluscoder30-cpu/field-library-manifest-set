
import handposedetectionfield as S
LM=[[0,0],[10,0],[20,0],[30,0],[40,0],[10,10],[10,20],[10,30],[10,40],[30,10],[30,20],[30,30],[30,40],[50,10],[50,20],[50,30],[50,40],[70,10],[70,20],[70,30],[70,40]]
FIST=[[0,0]]+[[3,3]]*20
def test_count(): assert S.landmark_count(LM)==21
def test_centroid(): assert S.centroid(LM)==[35,19]
def test_bbox(): assert S.bounding_box(LM)==[0,0,70,40]
def test_angle_right(): assert S.joint_angle([[1,0],[0,0],[0,1]],0,1,2)==90
def test_angle_straight(): assert S.joint_angle([[1,0],[0,0],[-1,0]],0,1,2)==180
def test_angle_zero_len(): assert S.joint_angle([[0,0],[0,0],[0,1]],0,1,2)==0
def test_tips_len(): assert len(S.fingertip_distances(LM))==5
def test_tips_first(): assert S.fingertip_distances(LM)[0]==40
def test_mean_tip(): assert S.mean_tip_distance(LM)==sum(S.fingertip_distances(LM))//5
def test_span(): assert S.hand_span(LM)==50
def test_pose_open(): assert S.classify_pose(LM)==1
def test_pose_fist(): assert S.classify_pose(FIST)==0
def test_open(): assert S.is_open_hand(LM) is True
def test_not_open(): assert S.is_open_hand(FIST) is False
def test_centroid_empty(): assert S.centroid([])==[0,0]
def test_ordered():
    S.centroid(LM); assert S.last_call_ordered() is True
