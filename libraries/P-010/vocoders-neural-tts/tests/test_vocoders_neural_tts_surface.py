
import vocoderttsfield as V
MF=[[10,20,30,40],[5,5,5,5],[40,30,20,10]]
def test_weights_shape():
    w=V.stage_weights(4,6,7); assert len(w)==4 and len(w[0])==6
def test_weights_range():
    w=V.stage_weights(4,6,7); assert all(-10<=x<=10 for r in w for x in r)
def test_weights_deterministic(): assert V.stage_weights(3,3,1)==V.stage_weights(3,3,1)
def test_weights_seed_differs(): assert V.stage_weights(3,3,1)!=V.stage_weights(3,3,2)
def test_apply_len(): assert len(V.apply_stage([10,20,30,40],V.stage_weights(4,6,7)))==6
def test_apply_zero(): assert V.apply_stage([0,0,0,0],V.stage_weights(4,6,7))==[0]*6
def test_generate_len(): assert len(V.generate(MF,7))==9
def test_generate_deterministic(): assert V.generate(MF,7)==V.generate(MF,7)
def test_generate_zero(): assert V.generate([[0,0,0,0]],7)==[0,0,0]
def test_frame_energy(): assert V.frame_energy([3,4])==25
def test_total_energy(): assert V.total_energy([3,4])==25
def test_peak(): assert V.peak_amplitude([3,-7,2])==7
def test_rms(): assert V.rms_amplitude([3,4])==3
def test_checksum(): assert V.weight_checksum(2,2,0)==V.weight_checksum(2,2,0)
def test_ordered():
    V.generate(MF,7); assert V.last_call_ordered() is True
