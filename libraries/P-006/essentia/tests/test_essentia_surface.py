import math
import essentiafield as E

SIG = [math.sin(2 * math.pi * 2 * t / 16) for t in range(16)]
LOUD = [0.0] * 8 + [math.sin(2 * math.pi * 2 * t / 16) for t in range(8, 16)]

def test_window_hann_endpoints_and_peak():
    w = E.window("hann", 16); assert abs(w[0]) < 1e-9 and abs(w[8] - 1.0) < 1e-9 and len(w) == 16
def test_window_rectangular_and_hamming():
    assert E.window("rectangular", 4) == [1.0] * 4 and abs(E.window("hamming", 16)[0] - 0.08) < 1e-9
def test_window_unknown_rejected():
    try: E.window("nope", 8); assert False
    except ValueError: pass
def test_framecutter_counts_and_frames():
    fc = E.FrameCutter(list(range(32)), 16, 8); assert fc.num_frames() == 3 and fc.frame(1) == list(range(8, 24)) and fc.frame_size() == 16 and fc.hop_size() == 8
def test_framecutter_short_signal():
    assert E.FrameCutter([1.0, 2.0], 16, 8).num_frames() == 0
def test_framecutter_set_signal_resyncs():
    fc = E.FrameCutter(list(range(16)), 16, 16); fc.set_signal(list(range(32)))
    assert fc.num_frames() == 2 and fc.frame(1) == list(range(16, 32))
def test_framecutter_out_of_range():
    fc = E.FrameCutter(list(range(16)), 16, 16)
    try: fc.frame(1); assert False
    except IndexError: pass
def test_windowing_apply_hann_zeroes_first():
    out = E.Windowing("hann").apply([1.0] * 16); assert abs(out[0]) < 1e-9 and abs(out[8] - 1.0) < 1e-9
def test_spectrum_shape_and_peak():
    s = E.Spectrum(SIG, 16.0); mags = s.magnitudes()
    assert s.num_samples() == 16 and s.sample_freq() == 16.0 and len(s.spectrum()) == 9 and mags.index(max(mags)) == 2 and abs(mags[2] - 8.0) < 1e-6
def test_spectrum_power_bins_dominant():
    s = E.Spectrum(SIG, 16.0); assert abs(s.power_spectrum()[2] - 4.0) < 1e-6 and s.freq_bins()[2] == 2.0 and s.dominant_frequency() == 2.0
def test_spectrum_centroid():
    s = E.Spectrum(SIG, 16.0); assert abs(s.centroid() - 2.0) < 1e-6
def test_spectrum_rolloff_and_flatness_and_energy():
    s = E.Spectrum(SIG, 16.0); assert s.rolloff() == 2.0 and s.flatness() < 0.01 and abs(s.energy() - 8.0) < 1e-9
def test_spectrum_analysis_ordered():
    s = E.Spectrum(SIG, 16.0); assert s.analysis_ordered() is True and len(s.analysis_stamps()) == 2
def test_spectral_flux():
    assert E.spectral_flux([1.0, 1.0], [3.0, 0.5]) == 2.0 and E.spectral_flux([1.0], [1.0]) == 0.0
def test_rms_and_zcr():
    assert abs(E.rms([1.0, -1.0, 1.0, -1.0]) - 1.0) < 1e-9 and abs(E.zero_crossing_rate([1.0, -1.0, 1.0, -1.0]) - 1.0) < 1e-9 and E.rms([]) == 0.0
def test_pitch_estimate():
    frame = [math.sin(2 * math.pi * 4 * t / 64) for t in range(64)]
    p = E.PitchEstimator(64.0, min_freq=2.0, max_freq=20.0); assert abs(p.estimate(frame) - 4.0) < 1e-9 and p.clarity(frame) == 1.0 and p.sample_freq() == 64.0
def test_pitch_silence():
    p = E.PitchEstimator(64.0); assert p.estimate([0.0] * 32) == 0.0
def test_onset_detection_function_and_onsets():
    frames = [LOUD[i:i + 8] for i in range(0, 16, 8)] + [SIG[:8]]
    d = E.OnsetDetector(threshold=0.1, sample_freq=16.0); df = d.detection_function(frames)
    assert df[0] == 0.0 and len(df) == 3 and d.threshold() == 0.1
def test_onset_quiet_signal_none():
    frames = [[0.0] * 8, [0.0] * 8, [0.0] * 8]
    assert E.OnsetDetector(threshold=0.5, sample_freq=16.0).onsets(frames) == []
def test_streaming_chain_run_and_order():
    ch = E.StreamingChain(16, 16, 16.0, window_type="rectangular"); out = ch.run(SIG + SIG)
    assert out == [2.0, 2.0] and ch.last_output() == [2.0, 2.0] and ch.run_ordered() is True and len(ch.run_stamps()) == 2
def test_streaming_pooled_centroid():
    ch = E.StreamingChain(16, 16, 16.0, window_type="rectangular"); assert abs(ch.pooled_centroid(SIG + SIG) - 2.0) < 1e-6
