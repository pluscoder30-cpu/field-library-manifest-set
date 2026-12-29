
import math
import audiosamplingsrccodecfield as A
def test_output_length_up(): assert A.output_length(100, 8000, 16000)==200
def test_output_length_down(): assert A.output_length(100, 16000, 8000)==50
def test_output_length_same(): assert A.output_length(7, 44100, 44100)==7
def test_factor(): assert A.resample_factor(8000, 16000)==2.0
def test_resample_identity(): assert A.resample([0.0, 0.5, 1.0], 8000, 8000)==[0.0, 0.5, 1.0]
def test_resample_up_len(): assert len(A.resample([0.0, 1.0], 1, 2))==4
def test_resample_up_endpoints():
    r=A.resample([0.0, 1.0], 1, 2); assert r[0]==0.0 and r[-1]==1.0
def test_resample_down(): assert A.resample([0.0, 1.0, 2.0, 3.0], 2, 1)==[0.0, 3.0]
def test_resample_empty(): assert A.resample([], 8000, 16000)==[]
def test_to_float(): assert A.to_float([32767, -32768, 0], 16)==[32767/32768, -1.0, 0.0]
def test_from_float(): assert A.from_float([0.25, -0.25, 0.0], 16)==[8192, -8192, 0]
def test_format_roundtrip(): assert A.from_float(A.to_float([16384], 16), 16)==[16384]
def test_peak(): assert A.peak([0.1, -0.9, 0.3])==0.9
def test_mean(): assert A.mean_value([1.0, 2.0, 3.0])==2.0
def test_rms(): assert math.isclose(A.rms([3.0, 4.0]), math.sqrt(12.5))
def test_clip_count(): assert A.clip_count([0.1, 0.95, -0.99, 0.5], 0.9)==2
def test_crossing_count(): assert A.crossing_count([1.0, -1.0, 1.0, 1.0, -0.5])==3
def test_digest_len(): assert len(A.frame_digest([1, 2, 3]))==64
def test_digest_deterministic(): assert A.frame_digest([1, 2, 3])==A.frame_digest([1, 2, 3])
def test_ordered():
    A.resample([0.0, 1.0], 1, 2); assert A.last_call_ordered() is True
