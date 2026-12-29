
import featureextractionfield as F
SIG=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16]
def test_frames(): assert F.frame_signal(SIG,8,4)==[SIG[0:8],SIG[4:12],SIG[8:16]]
def test_frame_count(): assert F.frame_count(SIG,8,4)==3
def test_frame_energies(): assert F.frame_energies([1,2,3,4],4,4)==[30]
def test_mel_boundaries_ends():
    b=F.mel_boundaries(16,4); assert b[0]==0 and b[-1]==16 and len(b)==5
def test_mel_boundaries_mono():
    b=F.mel_boundaries(16,4); assert all(b[i]<=b[i+1] for i in range(4))
def test_mel_band_total():
    fr=[1,2,3,4,5,6,7,8]; assert sum(F.mel_band_energies(fr,4))==sum(x*x for x in fr)
def test_mel_band_count(): assert len(F.mel_band_energies([1,2,3,4,5,6,7,8],4))==4
def test_log_band_zero(): assert F.log_band_energies_x1000([0,0,0,0],2)==[0,0]
def test_cepstral_len(): assert len(F.cepstral_coefficients([1,2,3,4,5,6,7,8],4,3))==3
def test_cepstral_zero(): assert F.cepstral_coefficients([0,0,0,0,0,0,0,0],4,3)==[0,0,0]
def test_feature_vector_len(): assert len(F.feature_vector(SIG,8,4,4,3))==3
def test_feature_vector_deterministic(): assert F.feature_vector(SIG,8,4,4,3)==F.feature_vector(SIG,8,4,4,3)
def test_mean_frame_energy(): assert F.mean_frame_energy([1,2,3,4],4,4)==30
def test_mean_empty(): assert F.mean_frame_energy([1,2],4,4)==0
def test_ordered():
    F.frame_energies(SIG,8,4); assert F.last_call_ordered() is True
