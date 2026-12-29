import math
import extendedkalmanfilterfield as E

LM = [0.0, 0.0]

def test_range_bearing_345():
    rb = E.range_bearing([3.0, 4.0, 0.0, 0.0], LM)
    assert rb[0] == 5.0 and abs(rb[1] - math.atan2(4.0, 3.0)) < 1e-15
def test_range_bearing_jacobian_known():
    H = E.range_bearing_jacobian([3.0, 4.0, 0.0, 0.0], LM)
    assert abs(H[0][0] - 0.6) < 1e-15 and abs(H[0][1] - 0.8) < 1e-15
    assert abs(H[1][0] - (-4.0 / 25.0)) < 1e-15 and abs(H[1][1] - (3.0 / 25.0)) < 1e-15
    assert H[0][2] == 0.0 and H[1][3] == 0.0
def test_jacobian_matches_finite_difference():
    st = [2.0, 1.0, 0.5, -0.5]
    H = E.range_bearing_jacobian(st, LM)
    eps = 1e-6
    for j in range(2):
        up = list(st); up[j] += eps
        dn = list(st); dn[j] -= eps
        fd = [(a - b) / (2 * eps) for a, b in zip(E.range_bearing(up, LM), E.range_bearing(dn, LM))]
        assert abs(fd[0] - H[0][j]) < 1e-5 and abs(fd[1] - H[1][j]) < 1e-5
def test_wrap_angle():
    assert abs(E.wrap_angle(3 * math.pi) - math.pi) < 1e-12
    assert abs(E.wrap_angle(-3 * math.pi) - math.pi) < 1e-12
    assert E.wrap_angle(0.5) == 0.5
def test_predict_linear_part():
    F = E.transition_jacobian(1.0)
    x, P = E.predict([1.0, 2.0, 0.5, -0.5], [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]], F, E.process_noise(1.0, 0.0))
    assert x == [1.5, 1.5, 0.5, -0.5]
def test_update_at_exact_measurement_keeps_state():
    st = [3.0, 4.0, 0.0, 0.0]
    P = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]
    hx = E.range_bearing(st, LM); H = E.range_bearing_jacobian(st, LM)
    x, P2, y, S = E.update(st, P, hx, hx, H, [[0.1, 0.0], [0.0, 0.01]])
    assert y == [0.0, 0.0]
    assert all(abs(a - b) < 1e-12 for a, b in zip(x, st))
def test_step_track_moves_toward_measurement():
    x0 = [10.0, 10.0, 0.0, 0.0]
    P0 = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]
    true = [8.0, 6.0, 0.0, 0.0]
    z = E.range_bearing(true, LM)
    x, P, y = E.step_track(x0, P0, z, LM, 1.0, 0.01, 0.25, 0.01)
    d_before = math.hypot(x0[0] - true[0], x0[1] - true[1])
    d_after = math.hypot(x[0] - true[0], x[1] - true[1])
    assert d_after < d_before
def test_run_track_tracks_moving_target():
    # target moves +x at 1/step from (5,5); landmark at origin; exact measurements
    meas = []
    for k in range(1, 11):
        meas.append(E.range_bearing([5.0 + k, 5.0, 1.0, 0.0], LM))
    out = E.run_track([4.0, 4.0, 0.0, 0.0], [[4.0, 0, 0, 0], [0, 4.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]], meas, LM, 1.0, 0.001, 0.04, 0.0004)
    last = out["states"][-1]
    assert abs(last[0] - 15.0) < 0.6 and abs(last[1] - 5.0) < 0.6
    assert len(out["states"]) == 10
def test_covariance_shrinks_after_updates():
    meas = [E.range_bearing([5.0, 5.0, 0.0, 0.0], LM)] * 5
    out = E.run_track([4.0, 4.0, 0.0, 0.0], [[4.0, 0, 0, 0], [0, 4.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]], meas, LM, 1.0, 0.001, 0.04, 0.0004)
    P = out["covariances"][-1]
    assert P[0][0] < 4.0 and P[1][1] < 4.0
def test_transition_jacobian_shape():
    F = E.transition_jacobian(0.5)
    assert F[0][2] == 0.5 and F[1][3] == 0.5 and F[0][0] == 1.0
def test_process_noise_scales():
    Q = E.process_noise(2.0, 0.5)
    assert Q[0][0] == 1.0 and Q[3][3] == 1.0 and Q[0][1] == 0.0
def test_call_stamps_ordered():
    E.run_track([4.0, 4.0, 0.0, 0.0], [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]], [E.range_bearing([5.0, 5.0, 0.0, 0.0], LM)], LM, 1.0, 0.01, 0.25, 0.01)
    assert E.last_call_ordered() is True and len(E.last_call_stamps()) == 2
