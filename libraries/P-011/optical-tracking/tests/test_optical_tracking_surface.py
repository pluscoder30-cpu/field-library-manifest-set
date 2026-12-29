
import opticaltrackingfield as S
SEQ=[[0,0],[3,4],[6,4],[6,8],[20,8]]
def test_count(): assert S.frame_count(SEQ)==5
def test_centroid(): assert S.marker_centroid(SEQ)==[7,4]
def test_bbox(): assert S.bounding_box(SEQ)==[0,0,20,8]
def test_steps(): assert S.step_displacements(SEQ)==[7,3,4,14]
def test_path(): assert S.path_length(SEQ)==28
def test_max_step(): assert S.max_step(SEQ)==14
def test_mean_speed(): assert S.mean_speed(SEQ)==7
def test_motion(): assert S.motion_estimate(SEQ)==[20,8,7]
def test_state_lost(): assert S.tracking_state(SEQ,10)==0
def test_state_locked(): assert S.tracking_state(SEQ,14)==1
def test_moving(): assert S.is_moving(SEQ,2) is True
def test_still(): assert S.is_moving([[5,5],[5,5]],0) is False
def test_empty_centroid(): assert S.marker_centroid([])==[0,0]
def test_empty_motion(): assert S.motion_estimate([])==[0,0,0]
def test_single_max(): assert S.max_step([[1,2]])==0
def test_ordered():
    S.path_length(SEQ); assert S.last_call_ordered() is True
