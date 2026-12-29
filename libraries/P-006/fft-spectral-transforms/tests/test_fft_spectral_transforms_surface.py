import math
import fftfield as F

SIG = [math.sin(2 * math.pi * 2 * t / 16) for t in range(16)]
SIG8 = [1.0, 2.0, 3.0, 4.0, 0.0, -1.0, -2.0, 0.5]

def close(a, b, tol=1e-9): return abs(a - b) < tol
def cclose(a, b, tol=1e-9): return abs(a.real - b.real) < tol and abs(a.imag - b.imag) < tol

def test_dft_constant_signal():
    out = F.dft([1.0, 1.0, 1.0, 1.0]); assert len(out) == 4 and cclose(out[0], 4.0 + 0j, 1e-9) and all(abs(out[k]) < 1e-9 for k in range(1, 4))
def test_dft_matches_known_bin():
    out = F.dft(SIG); assert abs(out[2] - (-8.0j)) < 1e-6 or abs(abs(out[2]) - 8.0) < 1e-6
def test_idft_round_trip():
    back = F.idft(F.dft(SIG8[:4] + SIG8[4:])); orig = SIG8
    assert all(cclose(back[i], orig[i], 1e-9) for i in range(8))
def test_fft_rejects_non_power_of_two():
    try: F.fft([1.0, 2.0, 3.0]); assert False
    except ValueError: pass
def test_fft_empty_rejected():
    try: F.fft([]); assert False
    except ValueError: pass
def test_fft_agrees_with_dft():
    a = F.fft(SIG8); b = F.dft(SIG8)
    assert len(a) == 8 and all(cclose(a[k], b[k], 1e-9) for k in range(8))
def test_fft_impulse_and_dc():
    imp = F.fft([1.0] + [0.0] * 7); assert all(cclose(v, 1.0 + 0j, 1e-9) for v in imp)
    dc = F.fft([1.0] * 8); assert cclose(dc[0], 8.0 + 0j, 1e-9) and all(abs(dc[k]) < 1e-9 for k in range(1, 8))
def test_ifft_round_trip():
    back = F.ifft(F.fft(SIG)); assert all(cclose(back[i], SIG[i], 1e-9) for i in range(16))
def test_rfft_half_spectrum():
    out = F.rfft(SIG); assert len(out) == 9 and abs(abs(out[2]) - 8.0) < 1e-6
def test_rfft_non_power_of_two_uses_full_spectrum():
    out = F.rfft([1.0, 2.0, 3.0]); assert len(out) == 2 and cclose(out[0], 6.0 + 0j, 1e-9)
def test_magnitude_spectrum_peak():
    mags = F.magnitude_spectrum(SIG); assert mags.index(max(mags)) == 2 and close(mags[2], 8.0, 1e-6)
def test_phase_spectrum_peak():
    ph = F.phase_spectrum(SIG); assert close(ph[2], -math.pi / 2, 1e-6)
def test_power_spectrum_peak():
    ps = F.power_spectrum(SIG); assert close(ps[2], 4.0, 1e-6)
def test_frequency_bins():
    bins = F.frequency_bins(16, 16.0); assert len(bins) == 9 and bins[2] == 2.0 and bins[-1] == 8.0
def test_fft_frequencies_wrap():
    fr = F.fft_frequencies(8, 8.0); assert fr == [0.0, 1.0, 2.0, 3.0, 4.0, -3.0, -2.0, -1.0]
def test_windows_endpoints_and_centre():
    h = F.hann_window(5); assert close(h[0], 0.0) and close(h[2], 1.0) and close(h[4], 0.0)
    hm = F.hamming_window(5); assert close(hm[0], 0.08, 1e-9) and close(hm[2], 1.0)
    bl = F.blackman_window(5); assert abs(bl[0]) < 1e-9 and close(bl[2], 1.0)
    assert F.rectangular_window(4) == [1.0, 1.0, 1.0, 1.0] and F.hann_window(1) == [1.0]
def test_window_dispatch_and_unknown():
    assert F.window("hann", 5) == F.hann_window(5) and F.WINDOWS == ["rectangular", "hann", "hamming", "blackman"]
    try: F.window("kaiser", 5); assert False
    except ValueError: pass
def test_apply_window():
    out = F.apply_window([1.0, 1.0, 1.0], F.hann_window(3)); assert close(out[0], 0.0) and close(out[1], 1.0)
    try: F.apply_window([1.0], [1.0, 1.0]); assert False
    except ValueError: pass
def test_transform_class_surface():
    t = F.SpectralTransform(SIG, 16.0)
    assert t.num_samples() == 16 and t.sample_freq() == 16.0 and len(t.spectrum()) == 9
    assert t.dominant_frequency() == 2.0 and t.freq_bins()[2] == 2.0
    assert close(t.magnitudes()[2], 8.0, 1e-6) and close(t.power_spectrum()[2], 4.0, 1e-6)
    assert close(t.phases()[2], -math.pi / 2, 1e-6)
def test_transform_analysis_ordered():
    t = F.SpectralTransform(SIG, 16.0); assert t.analysis_ordered() is True and len(t.analysis_stamps()) == 2
