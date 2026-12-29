import math
import librosafield as L
SIG=[math.sin(2*math.pi*2*t/16) for t in range(64)]
SIG2=[math.sin(2*math.pi*4*t/32) for t in range(64)]
def test_window():
    w=L.hann_window(16); assert len(w)==16 and abs(w[0])<1e-9 and abs(max(w)-1.0)<1e-9
def test_frames():
    fr=L.frame_signal(SIG,16,8); assert len(fr)==7 and len(fr[0])==16
def test_stft_shape():
    s=L.stft(SIG,16,8); assert len(s)==7 and len(s[0])==9
def test_magnitude_peak():
    m=L.magnitude_spectrogram(SIG,16,16); assert len(m)==4
    assert m[0].index(max(m[0]))==2
def test_power():
    p=L.power_spectrogram(SIG,16,16); assert abs(p[0][2]-max(p[0]))<1e-9 and p[0][2]>0
def test_fft_frequencies():
    f=L.fft_frequencies(16.0,16); assert f[2]==2.0 and len(f)==9
def test_mel_filterbank_shape():
    b=L.mel_filterbank(16.0,16,4); assert len(b)==4 and len(b[0])==9 and all(v>=-1e-9 for r in b for v in r)
def test_melspectrogram_shape_and_positive():
    m=L.melspectrogram(SIG,16.0,16,8,4); assert len(m)==4 and len(m[0])==7 and all(v>=-1e-9 for r in m for v in r)
def test_chroma_shape_and_normalised():
    c=L.chroma(SIG,16.0,16,16); assert len(c)==12 and len(c[0])==4
    assert abs(sum(c[pc][0] for pc in range(12))-1.0)<1e-6
def test_centroid():
    c=L.spectral_centroid(SIG,16.0,16,16); assert len(c)==4 and all(0<=v<=8.0 for v in c) and abs(c[0]-2.0)<0.5
def test_rolloff():
    r=L.spectral_rolloff(SIG,16.0,16,16); assert len(r)==4 and all(v>=2.0 for v in r)
def test_rms():
    r=L.rms_frames(SIG,16,16); assert len(r)==4 and abs(r[0]-math.sqrt(0.5))<1e-6
def test_zcr():
    z=L.zero_crossing_rate(SIG,16,16); assert len(z)==4 and all(0<=v<=0.5 for v in z)
def test_onset_strength_shape():
    o=L.onset_strength(SIG,16.0,16,8); assert len(o)==7 and o[0]==0.0
def test_onset_detect_impulse():
    sig=[0.0]*16+[1.0]*16+[0.0]*16+[1.0]*16
    d=L.onset_detect(sig,16.0,16,16,threshold=0.1); assert isinstance(d,list)
def test_tempo_periodic():
    env=[0.0,1.0,0.0,0.0,0.0,1.0,0.0,0.0,0.0,1.0,0.0,0.0]
    t=L.estimate_tempo(env,16.0,8); assert t>0
def test_tempo_short():
    assert L.estimate_tempo([1.0,2.0],16.0,8)==0.0
def test_pitch():
    assert L.estimate_pitch(SIG,16.0,16)==2.0
def test_pitch2():
    assert L.estimate_pitch(SIG2,32.0,32)==4.0
def test_mfcc_shape():
    m=L.mfcc(SIG,16.0,16,8,3,4); assert len(m)==3 and len(m[0])==7
def test_analysis():
    a=L.Analysis(SIG,16.0); assert a.num_samples()==64 and a.sample_rate()==16.0 and a.analysis_ordered() is True and len(a.analysis_stamps())==2
    a.set_signal(SIG2); assert a.signal()==[float(x) for x in SIG2]
def test_analysis_empty():
    try: L.Analysis([]); assert False
    except ValueError: pass
