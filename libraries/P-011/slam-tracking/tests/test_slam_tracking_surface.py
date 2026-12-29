
import slamtrackingfield as S
POSES=[[0,0,0],[3,4,10],[6,4,20],[6,8,30]]
OBS=[[2,10,10],[1,0,0],[2,99,99],[3,20,5]]
def test_count(): assert S.pose_count(POSES)==4
def test_traj(): assert S.trajectory_length(POSES)==14
def test_final(): assert S.final_pose(POSES)==[6,8,30]
def test_final_empty(): assert S.final_pose([])==[0,0,0]
def test_rot(): assert S.net_rotation(POSES)==30
def test_map(): assert S.landmark_map(OBS)==[[1,0,0],[2,10,10],[3,20,5]]
def test_map_size(): assert S.map_size(OBS)==3
def test_centroid(): assert S.landmark_centroid(OBS)==[10,5]
def test_mean_step(): assert S.mean_step(POSES)==4
def test_mean_single(): assert S.mean_step([[1,2,3]])==0
def test_tracked(): assert S.tracking_judgement(POSES,10)==1
def test_lost(): assert S.tracking_judgement(POSES,3)==0
def test_loop(): assert S.loop_closure_detected(POSES,20) is True
def test_no_loop(): assert S.loop_closure_detected(POSES,5) is False
def test_loop_single(): assert S.loop_closure_detected([[0,0,0]],99) is False
def test_ordered():
    S.trajectory_length(POSES); assert S.last_call_ordered() is True
