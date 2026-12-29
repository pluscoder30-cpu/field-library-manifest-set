import math
import parselmouthfield as P

SR = 16000.0
def tone(freq=200.0, n=1600, amp=0.5):
    return [amp * math.sin(2 * math.pi * freq * t / SR) for t in range(n)]
def snd(): return P.Sound(tone(), SR)
def vowel():
    return P.Sound([0.4 * math.sin(2 * math.pi * 500 * t / SR) + 0.3 * math.sin(2 * math.pi * 1500 * t / SR) for t in range(1600)], SR)

def test_sound_basics():
    s = snd(); assert s.num_samples() == 1600 and s.sample_freq() == SR and abs(s.duration() - 0.1) < 1e-12
def test_sound_values_roundtrip():
    s = snd(); v = s.values(); assert len(v) == 1600 and abs(v[0]) < 1e-12 and abs(s.get_value(40) - tone()[40]) < 1e-12
def test_sound_value_at_time():
    s = snd(); assert abs(s.get_value_at_time(0.0025) - tone()[40]) < 1e-9
def test_sound_mean_rms_energy():
    s = snd(); assert abs(s.mean()) < 1e-3 and abs(s.rms() - 0.5 / math.sqrt(2)) < 1e-3 and s.energy() > 0
def test_sound_intensity_positive():
    s = snd(); assert 80.0 < s.intensity() < 95.0
def test_sound_scaled():
    s = snd().scaled(2.0); assert abs(s.rms() - 2 * snd().rms()) < 1e-9 and s.num_samples() == 1600
def test_sound_empty_rejected():
    try: P.Sound([], SR); assert False
    except ValueError: pass
def test_sound_analysis_ordered():
    s = snd(); assert s.analysis_ordered() is True and len(s.analysis_stamps()) == 2
def test_pitch_frames_and_mean():
    p = snd().to_pitch(); assert p.num_frames() == 7 and abs(p.mean() - 200.0) < 1e-6
def test_pitch_voicing():
    p = snd().to_pitch(); assert p.count_voiced_frames() == 7 and p.voiced_fraction() == 1.0 and all(p.is_voiced(i) for i in range(7))
def test_pitch_value_at_time_and_range():
    p = snd().to_pitch(); assert abs(p.get_value_at_time(p.times()[0]) - 200.0) < 1e-6 and p.minimum() == 200.0 and p.maximum() == 200.0
def test_pitch_silence_unvoiced():
    p = P.Sound([0.0] * 1600, SR).to_pitch(); assert p.count_voiced_frames() == 0 and p.mean() == 0.0
def test_pitch_analysis_ordered():
    p = snd().to_pitch(); assert p.analysis_ordered() is True and len(p.analysis_stamps()) == 2
def test_intensity_track():
    it = snd().to_intensity(); assert it.num_frames() == 7 and abs(it.mean() - snd().intensity()) < 1.0 and it.maximum() >= it.minimum()
def test_intensity_value_at_time():
    it = snd().to_intensity(); assert abs(it.get_value_at_time(it.times()[0]) - it.values()[0]) < 1e-9
def test_harmonicity_sine_high():
    h = snd().to_harmonicity(); assert h.num_frames() == 7 and h.mean() > 5.0 and h.maximum() >= h.minimum()
def test_harmonicity_value_at_time():
    h = snd().to_harmonicity(); assert abs(h.get_value_at_time(h.times()[0]) - h.values()[0]) < 1e-9
def test_formant_peaks():
    f = vowel().to_formant(max_num_formants=5)
    assert f.num_frames() >= 1 and f.num_formants() == 5
    f1 = f.get_values(1); f2 = f.get_values(2)
    assert any(abs(v - 500.0) < 1e-6 for v in f1 + f2) and any(abs(v - 1500.0) < 1e-6 for v in f1 + f2)
def test_formant_value_at_time():
    f = vowel().to_formant(); t = f.times()[0]
    assert f.get_value_at_time(1, t) == f.get_values(1)[0]
def test_spectrogram_shape_and_power():
    sp = snd().to_spectrogram(); assert sp.num_frames() > 0 and len(sp.freq_bins()) == 41
    assert sp.power_at(200.0, sp.times()[0]) > 0.0
def test_manipulation_duration_scale():
    m = snd().to_manipulation(); out = m.duration_scaled(2.0)
    assert abs(out.num_samples() - 800) <= 1 and m.extract_original_sound().num_samples() == 1600
def test_manipulation_pitch_shift_length():
    m = snd().to_manipulation(); out = m.pitch_shifted(2.0)
    assert abs(out.num_samples() - 3198) <= 2
def test_manipulation_stamps_and_step():
    m = snd().to_manipulation(0.01); assert m.time_step() == 0.01 and m.run_ordered() is True and abs(m.duration() - 0.1) < 1e-12
