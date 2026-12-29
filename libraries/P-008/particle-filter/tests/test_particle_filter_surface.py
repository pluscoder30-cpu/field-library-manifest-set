import particlefilterfield as P

MEAS = [[float(k)] for k in range(1, 9)]
KW = dict(x0=[0.0], spread=[2.0], velocity=[1.0], dt=1.0, noise_scale=0.1, sigma=0.5, n_particles=200, seed="pf-board-p008")

def test_init_particles_count_and_determinism():
    a = P.ParticleFilter(50, "seed-a"); pa = a.init_particles([0.0], [1.0])
    b = P.ParticleFilter(50, "seed-a"); pb = b.init_particles([0.0], [1.0])
    assert len(pa) == 50 and pa == pb
    c = P.ParticleFilter(50, "seed-b"); pc = c.init_particles([0.0], [1.0])
    assert pc != pa
def test_init_particles_within_spread():
    pf = P.ParticleFilter(100, 7); ps = pf.init_particles([5.0], [2.0])
    assert all(3.0 <= p[0] <= 7.0 for p in ps)
def test_weights_sum_to_one_after_update():
    pf = P.ParticleFilter(100, 7); pf.init_particles([0.0], [2.0])
    ws = pf.update([0.5], 0.5)
    assert abs(sum(ws) - 1.0) < 1e-12 and all(w >= 0.0 for w in ws)
def test_ess_bounds():
    pf = P.ParticleFilter(100, 7); pf.init_particles([0.0], [2.0])
    assert abs(pf.effective_sample_size() - 100.0) < 1e-9
    pf.update([0.5], 0.5)
    ess = pf.effective_sample_size()
    assert 1.0 <= ess <= 100.0
def test_estimate_near_cluster():
    pf = P.ParticleFilter(200, 3); pf.init_particles([0.0], [1.0]); pf.update([0.2], 0.3)
    assert abs(pf.estimate()[0] - 0.2) < 0.25
def test_predict_moves_particles_by_velocity():
    pf = P.ParticleFilter(50, 11); before = pf.init_particles([0.0], [0.5])
    after = pf.predict([2.0], 1.0, 0.0)
    assert all(abs((a[0] - b[0]) - 2.0) < 1e-12 for a, b in zip(after, before))
def test_resample_preserves_count_and_resets_weights():
    pf = P.ParticleFilter(80, 5); pf.init_particles([0.0], [2.0]); pf.update([1.5], 0.4)
    ps = pf.resample()
    assert len(ps) == 80 and all(abs(w - 1.0 / 80) < 1e-15 for w in pf.weights)
def test_run_filter_deterministic():
    out1 = P.run_filter(measurements=MEAS, **KW)
    out2 = P.run_filter(measurements=MEAS, **KW)
    assert out1 == out2
def test_run_filter_tracks_motion():
    out = P.run_filter(measurements=MEAS, **KW)
    assert len(out["estimates"]) == 8
    assert abs(out["estimates"][-1][0] - 8.0) < 0.75
    assert abs(out["estimates"][0][0] - 1.0) < 0.75
def test_run_filter_ess_recorded_in_bounds():
    out = P.run_filter(measurements=MEAS, **KW)
    assert all(1.0 <= e <= 200.0 for e in out["ess"])
    assert abs(sum(out["weights"]) - 1.0) < 1e-9 or len(out["weights"]) == 200
def test_no_host_rng_stream_replays():
    a = P.ParticleFilter(10, "replay"); a.init_particles([0.0], [1.0])
    b = P.ParticleFilter(10, "replay"); b.init_particles([0.0], [1.0])
    assert a.predict([0.0], 1.0, 1.0) == b.predict([0.0], 1.0, 1.0)
def test_call_stamps_ordered():
    P.run_filter(measurements=MEAS[:2], **KW)
    assert P.last_call_ordered() is True and len(P.last_call_stamps()) == 2
