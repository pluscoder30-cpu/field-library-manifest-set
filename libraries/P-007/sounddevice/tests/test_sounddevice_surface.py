import sdffield as F
def test_gain(): assert all(abs(a-b)<1e-9 for a,b in zip(F.apply_gain([1.0,-1.0],0.0),[1.0,-1.0]))
def test_mix(): assert F.mix([[1,3],[3,1]])==[2.0,2.0]
def test_split_interleave():
    ch=F.split_channels([1,2,3,4],2); assert ch==[[1,3],[2,4]] and F.interleave(ch)==[1,2,3,4]
def test_resample_same(): assert F.resample([1,2,3],44100,44100)==[1,2,3]
def test_resample_double(): assert len(F.resample([0.0,1.0],8000,16000))==4
def test_frames_duration(): assert F.frames_for_duration(1.0,44100)==44100 and abs(F.duration_for_frames(44100,44100)-1.0)<1e-12
def test_check_settings(): assert F.check_input_settings(2,48000)["samplerate"]==48000
def test_check_bad():
    try: F.check_input_settings(0); assert False
    except ValueError: pass
def test_device_info(): assert F.default_device_info()["default_samplerate"]==44100.0
def test_play_block(): assert F.play_block([0.5,-0.25])["frames"]==2
def test_callback(): assert F.callback_block([1,2],lambda s: s*2)==[2,4]
def test_digest(): assert len(F.stream_digest([1,2]))==64
def test_stamps():
    F.play_block([1.0]); assert F.last_run_ordered() is True
