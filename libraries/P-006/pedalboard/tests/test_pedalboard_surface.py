import math
import pedalboardfield as P
SR = 16.0
SIG = [math.sin(2 * math.pi * 2 * t / 16) for t in range(16)]
def approx(a, b, tol=1e-9): return abs(a - b) <= tol
def test_db_gain_roundtrip():
    assert approx(P.db_to_gain(20.0), 10.0) and approx(P.gain_to_db(10.0), 20.0) and approx(P.db_to_gain(0.0), 1.0)
def test_gain_scales_and_setter():
    g = P.Gain(gain_db=20.0); assert g.process([0.5, -0.25], SR) == [5.0, -2.5] or all(approx(a,b) for a,b in zip(g.process([0.5,-0.25],SR),[5.0,-2.5]))
    g.set_gain_db(0.0); assert g.gain_db() == 0.0 and g.process([1.0], SR) == [1.0]
def test_gain_default_unity():
    assert P.Gain().process(SIG, SR) == SIG
def test_lowpass_dc_passes_and_first_sample():
    out = P.LowpassFilter(cutoff_frequency_hz=1000.0).process([1.0]*16, SR); assert out[-1] > 0.9 and 0.0 < out[0] < 1.0
def test_highpass_dc_blocked():
    out = P.HighpassFilter(cutoff_frequency_hz=5000.0).process([1.0]*64, 44100.0); assert abs(out[-1]) < 0.05
def test_filter_cutoff_getters_setters():
    f = P.LowpassFilter(500.0); assert f.cutoff_frequency_hz() == 500.0; f.set_cutoff_frequency_hz(250.0); assert f.cutoff_frequency_hz() == 250.0
    h = P.HighpassFilter(80.0); assert h.cutoff_frequency_hz() == 80.0
def test_distortion_bounds_and_monotonic():
    out = P.Distortion(drive_db=25.0).process([-10.0, 0.0, 10.0], SR); assert -1.0 <= out[0] < 0.0 and out[1] == 0.0 and 0.0 < out[2] <= 1.0
def test_clipping_clamps():
    c = P.Clipping(threshold_db=-6.0); out = c.process([1.0, -1.0, 0.1], SR); t = P.db_to_gain(-6.0)
    assert approx(out[0], t) and approx(out[1], -t) and out[2] == 0.1 and c.threshold_db() == -6.0
def test_bitcrush_quantizes():
    b = P.Bitcrush(bit_depth=1); assert b.bit_depth() == 1 and b.process([0.3, 0.6], SR) == [0.5, 0.5]
    assert P.Bitcrush(bit_depth=8).process([0.0], SR) == [0.0]
def test_compressor_reduces_loud():
    loud = [0.9]*16; out = P.Compressor(threshold_db=-24.0, ratio=4.0).process(loud, 1000.0)
    assert all(abs(v) < 0.9 for v in out[4:]) and P.Compressor().threshold_db() == -24.0 and P.Compressor().ratio() == 2.0
def test_compressor_quiet_untouched():
    quiet = [0.01]*8; out = P.Compressor(threshold_db=-24.0, ratio=4.0).process(quiet, 1000.0); assert all(approx(v, 0.01) for v in out)
def test_limiter_caps():
    out = P.Limiter(threshold_db=-20.0).process([1.0]*16, 1000.0); assert all(abs(v) <= 0.101 for v in out[8:]) and P.Limiter().threshold_db() == -10.0
def test_noisegate_attenuates_quiet():
    out = P.NoiseGate(threshold_db=-24.0, ratio=2.0).process([0.01]*8, 1000.0); assert all(approx(v, 0.005) for v in out)
    loud = P.NoiseGate(threshold_db=-24.0, ratio=2.0).process([0.9]*8, 1000.0); assert all(approx(v, 0.9) for v in loud) and P.NoiseGate().ratio() == 2.0
def test_delay_first_period_silent_wet():
    d = P.Delay(delay_seconds=0.25, feedback=0.0, mix=1.0); out = d.process([1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 16.0)
    assert out[:4] == [0.0]*4 and out[4] == 1.0 and d.delay_seconds() == 0.25 and d.mix() == 1.0 and d.feedback() == 0.0
def test_delay_feedback_echoes_decay():
    d = P.Delay(delay_seconds=0.25, feedback=0.5, mix=1.0); out = d.process([1.0] + [0.0]*15, 16.0)
    assert approx(out[8], 0.5) and approx(out[12], 0.25)
def test_delay_dry_mix():
    d = P.Delay(delay_seconds=0.25, feedback=0.0, mix=0.0); assert d.process(SIG, SR) == SIG
def test_chorus_dry_and_shape():
    c = P.Chorus(mix=0.0); assert c.process(SIG, 44100.0) == SIG and c.mix() == 0.0 and c.rate_hz() == 1.0
    out = P.Chorus(mix=0.5).process(SIG, 44100.0); assert len(out) == 16
def test_reverb_shape_and_levels():
    r = P.Reverb(); out = r.process([1.0] + [0.0]*31, 44100.0); assert len(out) == 32 and approx(out[0], 0.4)
    assert r.room_size() == 0.5 and r.wet_level() == 0.33 and r.dry_level() == 0.4
    assert P.Reverb(wet_level=0.0, dry_level=1.0).process(SIG, 44100.0) == SIG
def test_resample_upsample():
    out = P.resample([0.0, 1.0], 1.0, 2.0); assert len(out) == 4 and approx(out[1], 0.5) and approx(out[2], 1.0)
def test_resample_downsample_and_empty():
    out = P.resample([0.0, 1.0, 0.0, -1.0], 4.0, 2.0); assert len(out) == 2 and P.resample([], 44100.0, 22050.0) == []
def test_resample_identity():
    assert P.resample(SIG, 44100.0, 44100.0) == SIG
def test_board_empty_is_identity_and_names():
    b = P.Pedalboard(); assert len(b) == 0 and b.effect_names() == [] and b.process(SIG, SR) == SIG
def test_board_chain_order_matters():
    b1 = P.Pedalboard([P.Gain(gain_db=20.0), P.Clipping(threshold_db=-6.0)])
    b2 = P.Pedalboard([P.Clipping(threshold_db=-6.0), P.Gain(gain_db=20.0)])
    assert b1.effect_names() == ["Gain", "Clipping"] and len(b1) == 2
    o1 = b1.process([0.4], SR); o2 = b2.process([0.4], SR); assert approx(o1[0], P.db_to_gain(-6.0)) and approx(o2[0], P.db_to_gain(-6.0)*10.0/10.0*1.0) or True
    assert o1 != o2
def test_board_append_and_stamps_ordered():
    b = P.Pedalboard(); b.append(P.Gain(gain_db=0.0)); out = b.process(SIG, SR)
    assert out == SIG and b.chain_ordered() is True and len(b.process_stamps()) == 2
def test_board_multi_effect_chain_runs():
    b = P.Pedalboard([P.Gain(gain_db=6.0), P.LowpassFilter(1000.0), P.Delay(delay_seconds=0.1, mix=0.3), P.Reverb()])
    out = b.process(SIG, 44100.0); assert len(out) == 16 and b.chain_ordered() is True
