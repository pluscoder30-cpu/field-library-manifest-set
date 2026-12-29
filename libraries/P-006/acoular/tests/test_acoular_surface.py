import math
import acoularfield as A

GEOM = [[0.0, 0.0, 0.0], [0.1, 0.0, 0.0], [0.0, 0.1, 0.0], [0.1, 0.1, 0.0]]
SIG = [math.sin(2 * math.pi * 2 * t / 16) for t in range(16)]

def geom(): return A.MicGeom(GEOM)
def sigs(): return [list(SIG), list(SIG), list(SIG), list(SIG)]

def test_geom_count_and_positions():
    g = geom(); assert g.count() == 4 and g.position(1) == [0.1, 0.0, 0.0] and g.positions() == GEOM
def test_geom_centre():
    c = geom().centre(); assert all(abs(c[k] - [0.05, 0.05, 0.0][k]) < 1e-9 for k in range(3))
def test_geom_distance_and_aperture():
    g = geom(); assert abs(g.distance(0, 3) - math.sqrt(0.02)) < 1e-9 and abs(g.aperture() - math.sqrt(0.02)) < 1e-9
def test_geom_distances_to():
    d = geom().distances_to([0.0, 0.0, 1.0]); assert len(d) == 4 and abs(d[0] - 1.0) < 1e-9
def test_geom_empty_rejected():
    try: A.MicGeom([]); assert False
    except ValueError: pass
def test_spectrum_shape():
    s = A.Spectrum(SIG, 16.0); assert s.num_samples() == 16 and s.sample_freq() == 16.0 and len(s.spectrum()) == 9
def test_spectrum_magnitudes_peak():
    s = A.Spectrum(SIG, 16.0); mags = s.magnitudes(); assert mags.index(max(mags)) == 2 and abs(mags[2] - 8.0) < 1e-6
def test_spectrum_power_and_bins():
    s = A.Spectrum(SIG, 16.0); ps = s.power_spectrum(); assert abs(ps[2] - 4.0) < 1e-6 and s.freq_bins()[2] == 2.0
def test_spectrum_dominant_frequency():
    assert A.Spectrum(SIG, 16.0).dominant_frequency() == 2.0
def test_spectrum_analysis_ordered():
    s = A.Spectrum(SIG, 16.0); assert s.analysis_ordered() is True and len(s.analysis_stamps()) == 2
def test_beamformer_delays_zero_at_source_plane():
    b = A.Beamformer(geom(), 16000.0); d = b.steering_delays([0.05, 0.05, 0.0])
    assert len(d) == 4 and all(abs(x - d[0]) < 1e-9 for x in d)
def test_beamformer_output_aligned():
    b = A.Beamformer(geom(), 16000.0); out = b.output(sigs(), [0.05, 0.05, 0.0])
    # equal delay of 3 samples at every microphone (0.0707 m / 343 m/s * 16000 Hz = 3.298, rounded)
    assert len(out) == 16 and all(abs(out[t] - (SIG[t - 3] if t >= 3 else 0.0)) < 1e-9 for t in range(16))
def test_beamformer_power_and_level():
    b = A.Beamformer(geom(), 16000.0); p = b.power(sigs(), [0.05, 0.05, 0.0])
    assert abs(p - 0.375) < 1e-9 and b.level_db(sigs(), [0.05, 0.05, 0.0]) > 80.0
def test_beamformer_run_ordered():
    b = A.Beamformer(geom(), 16000.0); b.output(sigs(), [0.05, 0.05, 0.0])
    assert b.run_ordered() is True and len(b.run_stamps()) == 2
def test_beamformer_wrong_channel_count():
    b = A.Beamformer(geom(), 16000.0)
    try: b.output([list(SIG)], [0.0, 0.0, 1.0]); assert False
    except ValueError: pass
def test_cross_spectrum_matrix():
    specs = [A.Spectrum(s, 16.0).spectrum() for s in sigs()]
    cs = A.CrossSpectrum(specs); csm = cs.cross_spectral_matrix()
    assert cs.num_channels() == 4 and len(csm) == 9 and len(csm[0]) == 16
    assert abs(csm[2][0] - (8.0 ** 2)) < 1e-6 or abs(abs(csm[2][0]) - 64.0) < 1e-6
def test_cross_spectrum_steering_and_beam_power():
    specs = [A.Spectrum(s, 16.0).spectrum() for s in sigs()]
    cs = A.CrossSpectrum(specs); w = cs.steering_vector(geom(), [0.05, 0.05, 0.0], 2.0)
    assert len(w) == 4 and all(abs(abs(v) - 1.0) < 1e-9 for v in w)
    bp = cs.beam_power(geom(), [0.05, 0.05, 0.0], 2.0, bin_index=2); assert bp > 0.0
def test_spl():
    assert abs(A.spl(2e-5) - 0.0) < 1e-9 and abs(A.spl(0.02) - 60.0) < 1e-6 and A.spl(0.0) == 0.0
