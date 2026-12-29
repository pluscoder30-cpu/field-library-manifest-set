import kalmanfilterfield as K

F1 = [[1.0]]; H1 = [[1.0]]; Q0 = [[0.0]]; R1 = [[1.0]]

def test_predict_identity():
    x, P = K.predict([1.0], [[2.0]], F1, Q0)
    assert x == [1.0] and P == [[2.0]]
def test_predict_constant_velocity():
    F = [[1.0, 1.0], [0.0, 1.0]]
    x, P = K.predict([0.0, 2.0], [[1.0, 0.0], [0.0, 1.0]], F, [[0.0, 0.0], [0.0, 0.0]])
    assert x == [2.0, 2.0]
    assert P == [[2.0, 1.0], [1.0, 1.0]]
def test_predict_control_input():
    x, P = K.predict([0.0], [[1.0]], F1, Q0, B=[[1.0]], u=[3.0])
    assert x == [3.0]
def test_kalman_gain_scalar():
    assert K.kalman_gain([[1.0]], H1, R1) == [[0.5]]
def test_innovation():
    assert K.innovation([1.0], [4.0], H1) == [3.0]
def test_update_scalar_known():
    x, P, y, S = K.update([0.0], [[1.0]], [2.0], H1, R1)
    assert x == [1.0] and P == [[0.5]] and y == [2.0] and S == [[2.0]]
def test_step_matches_predict_update():
    x1, P1, _ = K.step([0.0], [[1.0]], [2.0], F1, H1, Q0, R1)
    xp, Pp = K.predict([0.0], [[1.0]], F1, Q0)
    x2, P2, _, _ = K.update(xp, Pp, [2.0], H1, R1)
    assert x1 == x2 and P1 == P2
def test_update_reduces_trace():
    _, P, _, _ = K.update([0.0, 0.0], [[4.0, 0.0], [0.0, 4.0]], [1.0], [[1.0, 0.0]], [[1.0]])
    assert K.trace_covariance(P) < 8.0
def test_run_filter_converges_to_measurements():
    out = K.run_filter([0.0], [[1.0]], [[5.0]] * 40, F1, H1, [[0.01]], R1)
    assert abs(out["states"][-1][0] - 5.0) < 0.2
    assert len(out["states"]) == 40 and len(out["innovations"]) == 40
def test_run_filter_2d_tracking():
    F = [[1.0, 1.0], [0.0, 1.0]]; H = [[1.0, 0.0]]
    meas = [[float(k)] for k in range(1, 9)]
    out = K.run_filter([0.0, 0.0], [[1.0, 0.0], [0.0, 1.0]], meas, F, H, [[0.001, 0.0], [0.0, 0.001]], [[0.1]])
    assert abs(out["states"][-1][0] - 8.0) < 0.5
    assert abs(out["states"][-1][1] - 1.0) < 0.3
def test_covariance_stays_symmetric():
    _, P, _, _ = K.update([0.0, 0.0], [[2.0, 0.3], [0.3, 1.0]], [1.0, -1.0], [[1.0, 0.0], [0.0, 1.0]], [[0.5, 0.0], [0.0, 0.5]])
    assert abs(P[0][1] - P[1][0]) < 1e-12
def test_trace_covariance():
    assert K.trace_covariance([[1.0, 9.0], [9.0, 2.0]]) == 3.0
def test_call_stamps_ordered():
    K.run_filter([0.0], [[1.0]], [[1.0]], F1, H1, Q0, R1)
    assert K.last_call_ordered() is True and len(K.last_call_stamps()) == 2
