import soxfield as F
def test_gain0(): assert F.gain([1.0,-2.0],0.0)==[1.0,-2.0]
def test_volume(): assert F.volume([1,2],2.0)==[2,4]
def test_dc(): assert F.dc_shift([1,2],0.5)==[1.5,2.5]
def test_reverse(): assert F.reverse([1,2,3])==[3,2,1]
def test_trim(): assert F.trim([1,2,3,4],1,3)==[2,3]
def test_pad(): assert F.pad([1],1,1)==[0.0,1,0.0]
def test_concat(): assert F.concat([1,2],[3])==[1,2,3]
def test_resample_len(): assert len(F.resample([0.0,1.0],8000,16000))==4
def test_mono_stereo(): assert F.to_mono([1,3,2,4])==[2.0,3.0] and F.to_stereo([1,2])==[1,1,2,2]
def test_stats():
    s=F.stats([1.0,-1.0]); assert s["length"]==2 and s["max"]==1.0 and abs(s["rms"]-1.0)<1e-12
def test_norm(): assert F.norm([0.5,-0.5])==[1.0,-1.0]
def test_fade(): assert F.fade([1.0,1.0,1.0],2,0)[0]==0.0
def test_digest(): assert len(F.effect_digest([1]))==64
def test_stamps():
    F.gain([1.0],3.0); assert F.last_run_ordered() is True
