import math
import mnefield as M

SF = 16.0
NAMES = ["Cz", "Pz", "Oz"]
def sine(freq, n=16, amp=1.0): return [amp * math.sin(2 * math.pi * freq * t / SF) for t in range(n)]
def info(): return M.create_info(NAMES, SF, ["eeg", "eeg", "eeg"])
def raw():
    return M.RawData([sine(2), sine(2, amp=2.0), sine(4)], info())
def epochs():
    ep1 = [sine(2), sine(2), sine(2)]
    ep2 = [[x + 0.5 for x in ch] for ch in ep1]
    ep3 = [sine(2, amp=10.0), sine(2), sine(2)]
    return M.Epochs([ep1, ep2, ep3], info(), events=[1, 1, 2], tmin=-0.25)

def test_info_surface():
    i = info(); assert i.ch_names() == NAMES and i.sfreq() == SF and i.n_channels() == 3 and i.ch_types() == ["eeg"] * 3 and i.channel_index("Pz") == 1
def test_info_empty_rejected():
    try: M.create_info([], SF); assert False
    except ValueError: pass
def test_raw_shape_and_times():
    r = raw(); assert r.shape() == (3, 16) and r.n_times() == 16 and r.times()[4] == 0.25 and abs(r.times()[-1] - 15 / 16) < 1e-12
def test_raw_get_data_roundtrip():
    r = raw(); d = r.get_data(); assert abs(d[1][2] - 2.0) < 1e-9 and r.channel_data("Oz") == d[2]
def test_raw_mean_std():
    r = raw(); assert abs(r.channel_mean("Cz")) < 1e-9 and abs(r.channel_std("Cz") - math.sqrt(0.5)) < 1e-9
def test_raw_set_channel_and_scaling():
    r = raw(); r.set_channel_data("Cz", [1.0] * 16); assert r.channel_mean("Cz") == 1.0
    r.apply_scaling(2.0); assert r.channel_mean("Cz") == 2.0 and abs(r.channel_mean("Pz")) < 1e-9
def test_raw_crop():
    r = raw().crop(0.25, 0.5); assert r.shape() == (3, 5) and abs(r.get_data()[0][2] - (-1.0)) < 1e-9
def test_raw_pick_channels():
    r = raw().pick_channels(["Oz", "Cz"]); assert r.shape() == (2, 16) and r.info().ch_names() == ["Oz", "Cz"]
def test_filter_lowpass_keeps_low_removes_high():
    r = raw(); r.filter(l_freq=None, h_freq=3.0)
    d = r.get_data(); assert abs(d[0][2] - 1.0) < 1e-6 and all(abs(x) < 1e-6 for x in d[2])
def test_filter_highpass_removes_low():
    r = raw(); r.filter(l_freq=3.0, h_freq=None)
    d = r.get_data(); assert all(abs(x) < 1e-6 for x in d[0]) and abs(d[2][1] - 1.0) < 1e-6
def test_filter_ordered():
    r = raw(); r.filter(h_freq=3.0); assert r.filter_ordered() is True and len(r.filter_stamps()) == 2
def test_filter_data_function():
    out = M.filter_data([sine(2), sine(6)], SF, None, 3.0)
    assert abs(out[0][2] - 1.0) < 1e-6 and all(abs(x) < 1e-6 for x in out[1])
def test_epochs_surface():
    e = epochs(); assert len(e) == 3 and e.events() == [1, 1, 2] and e.times()[0] == -0.25 and len(e.get_data()) == 3
def test_epochs_creation_ordered():
    e = epochs(); assert e.creation_ordered() is True and len(e.creation_stamps()) == 2
def test_epochs_select():
    e = epochs().select(1); assert len(e) == 2 and e.events() == [1, 1]
    assert len(epochs().select(9)) == 0
def test_epochs_average():
    ev = epochs().average(); d = ev.data()
    assert ev.shape() == (3, 16) and abs(d[0][2] - ((1.0 + 1.5 + 10.0) / 3)) < 1e-9
def test_evoked_times_window_peak():
    ev = epochs().average()
    assert ev.times()[0] == -0.25 and abs(ev.window_mean("Cz", -0.25, 0.75) - sum(ev.data()[0]) / 16) < 1e-9
    name, t, amp = ev.peak(); assert name == "Cz" and abs(abs(amp) - 12.5 / 3) < 1e-9
def test_evoked_average_ordered():
    ev = epochs().average(); assert ev.average_ordered() is True and len(ev.average_stamps()) == 2
def test_epochs_baseline_correct():
    e = epochs().baseline_correct((None, 0.0))
    d = e.get_data(); seg = d[1][0][0:4]
    assert abs(sum(seg) / len(seg)) < 1e-9
def test_epochs_peak_to_peak_and_drop_bad():
    e = epochs(); assert abs(e.peak_to_peak(0) - 2.0) < 1e-9
    kept = e.drop_bad(5.0); assert len(kept) == 2 and kept.events() == [1, 1]
    assert len(e.drop_bad(1.0)) == 0
def test_psd_and_dominant():
    freqs, p = M.psd([sine(2), sine(4)], SF)
    assert freqs[2] == 2.0 and abs(p[0][2] - 4.0) < 1e-6 and M.dominant_frequency([sine(2), sine(4)], SF) in (2.0, 4.0)
def test_band_power():
    bp_in = M.band_power([sine(2)], SF, 1.0, 3.0); bp_out = M.band_power([sine(2)], SF, 5.0, 7.0)
    assert bp_in > 0.0 and bp_out < 1e-9
def test_spectrogram():
    freqs, times, power = M.spectrogram(sine(2), SF, window=8, step=4)
    assert freqs[1] == 2.0 and len(times) == 3 and len(power) == 3 and abs(power[0][1] - 2.0) < 1e-6
