import math
import sundialsfield as S

def approx(a, b, tol=1e-6): return abs(a - b) <= tol

def test_nvector_ops():
    assert S.nv_add([1, 2], [3, 4]) == [4, 6]
    assert S.nv_scale(2.0, [1, -1]) == [2, -2]
    assert S.nv_linear_sum(1.0, [1, 1], 2.0, [1, 2]) == [3, 5]
    assert approx(S.nv_dot([1, 2], [3, 4]), 11.0)
    assert approx(S.nv_norm([3, 4]), 5.0)
def test_cvode_exponential_decay():
    ts, ys = S.cvode_solve(lambda t, y: [-y[0]], 0.0, [1.0], 1.0, h=0.01)
    assert approx(ys[-1][0], math.exp(-1), 1e-7)
def test_cvode_growth():
    ts, ys = S.cvode_solve(lambda t, y: [y[0]], 0.0, [1.0], 1.0, h=0.01)
    assert approx(ys[-1][0], math.e, 1e-7)
def test_cvode_harmonic_oscillator():
    f = lambda t, y: [y[1], -y[0]]
    ts, ys = S.cvode_solve(f, 0.0, [1.0, 0.0], math.pi / 2, h=(math.pi / 2) / 1600)
    assert approx(ys[-1][0], 0.0, 1e-6) and approx(ys[-1][1], -1.0, 1e-6)
def test_cvode_time_dependent():
    ts, ys = S.cvode_solve(lambda t, y: [math.cos(t)], 0.0, [0.0], 1.0, h=0.005)
    assert approx(ys[-1][0], math.sin(1.0), 1e-8)
def test_cvode_system_decay():
    f = lambda t, y: [-y[0] + y[1], -y[1]]
    ts, ys = S.cvode_solve(f, 0.0, [0.0, 1.0], 1.0, h=0.005)
    assert approx(ys[-1][1], math.exp(-1), 1e-8)
    assert approx(ys[-1][0], math.exp(-1) * 1.0, 1e-6)
def test_arkode_decay():
    ts, ys = S.arkode_solve(lambda t, y: [-2 * y[0]], 0.0, [1.0], 1.0, h=0.01)
    assert approx(ys[-1][0], math.exp(-2), 1e-7)
def test_kinsol_scalar():
    y = S.kinsol_solve(lambda y: [y[0] ** 2 - 2.0], [1.0])
    assert approx(y[0], math.sqrt(2), 1e-9)
def test_kinsol_system():
    F = lambda y: [y[0] + y[1] - 3.0, y[0] - y[1] - 1.0]
    y = S.kinsol_solve(F, [0.0, 0.0])
    assert approx(y[0], 2.0, 1e-9) and approx(y[1], 1.0, 1e-9)
def test_kinsol_nonlinear_system():
    F = lambda y: [y[0] ** 2 + y[1] ** 2 - 1.0, y[0] - y[1]]
    y = S.kinsol_solve(F, [0.5, 0.4])
    assert approx(y[0], math.sqrt(0.5), 1e-8) and approx(y[1], math.sqrt(0.5), 1e-8)
def test_ida_decay_dae():
    # F = y' + y = 0 with y(0)=1 -> y = e^-t
    F = lambda t, y, yp: [yp[0] + y[0]]
    ts, ys = S.ida_solve(F, 0.0, [1.0], [-1.0], 1.0, h=0.01)
    assert approx(ys[-1][0], math.exp(-1), 5e-3)
def test_ida_algebraic_constraint():
    # y' = -y + z, 0 = y + z - 1 -> z = 1-y, y' = 1-2y, y(0)=0 -> y=(1-e^-2t)/2
    def F(t, y, yp):
        return [yp[0] + y[0] - y[1], y[0] + y[1] - 1.0]
    ts, ys = S.ida_solve(F, 0.0, [0.0, 1.0], [1.0, -1.0], 1.0, h=0.005)
    assert approx(ys[-1][0], (1 - math.exp(-2)) / 2, 5e-3)
    assert approx(ys[-1][0] + ys[-1][1], 1.0, 1e-6)
def test_cvode_trajectory_shape():
    ts, ys = S.cvode_solve(lambda t, y: [-y[0]], 0.0, [2.0], 0.5, h=0.1)
    assert len(ts) == 6 and len(ys) == 6 and approx(ys[0][0], 2.0)
def test_call_stamps_ordered():
    S.cvode_solve(lambda t, y: [-y[0]], 0.0, [1.0], 0.2, h=0.1)
    assert S.last_call_ordered() is True and len(S.last_call_stamps()) == 2
