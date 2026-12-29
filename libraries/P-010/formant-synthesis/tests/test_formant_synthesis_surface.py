
import formantsynthesisfield as S
FM=[[500,60],[1500,90],[2500,120]]
def test_coeffs_len(): assert len(S.resonator_coefficients(500,60,8000))==2
def test_coeffs_deterministic(): assert S.resonator_coefficients(500,60,8000)==S.resonator_coefficients(500,60,8000)
def test_coeffs_b_sign(): assert S.resonator_coefficients(500,60,8000)[1]<0
def test_synth_len(): assert len(S.synthesize(64,FM,8000,100,1000))==64
def test_synth_first(): assert S.synthesize(8,FM,8000,100,1000)[0]==3000
def test_synth_silent(): assert S.synthesize(16,FM,8000,100,0)==[0]*16
def test_synth_nonzero(): assert any(v!=0 for v in S.synthesize(64,FM,8000,100,1000))
def test_sample_count(): assert S.sample_count([1,2,3])==3
def test_total_energy(): assert S.total_energy([3,4])==25
def test_peak(): assert S.peak_amplitude([3,-7,2])==7
def test_rms(): assert S.rms_amplitude([3,4])==3
def test_rms_empty(): assert S.rms_amplitude([])==0
def test_frequencies(): assert S.formant_frequencies(FM)==[500,1500,2500]
def test_dominant(): assert S.dominant_formant(FM)==2
def test_ordered():
    S.synthesize(8,FM,8000,100,1000); assert S.last_call_ordered() is True
