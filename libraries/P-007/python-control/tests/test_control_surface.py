import math
import controlfield as C

SYS = C.ss([[-1.0]], [[1.0]], [[1.0]], [[0.0]])
SYS2 = C.ss([[0.0, 1.0], [-2.0, -3.0]], [[0.0], [1.0]], [[1.0, 0.0]], [[0.0]])

def approx(a, b, tol=1e-9): return abs(a - b) <= tol

def test_pole_first_order():
    assert approx(C.poles(SYS)[0].real, -1.0)
def test_poles_second_order():
    ps = sorted(C.poles(SYS2), key=lambda z: z.real)
    assert approx(ps[0].real, -2.0) and approx(ps[1].real, -1.0)
def test_dcgain_first_order():
    assert approx(C.dcgain(SYS)[0][0], 1.0)
def test_dcgain_second_order():
    assert approx(C.dcgain(SYS2)[0][0], 0.5)
def test_evalfr_dc():
    assert approx(C.evalfr(SYS, 0.0)[0][0].real, 1.0)
def test_evalfr_first_order():
    v = C.evalfr(SYS, 1.0)[0][0]
    assert approx(v.real, 0.5) and approx(v.imag, -0.5)
def test_step_response_settles():
    T, y, x = C.step_response(SYS, [i * 0.05 for i in range(201)])
    assert approx(y[-1], 1.0, 1e-4) and approx(y[0], 0.0)
def test_step_response_second_order():
    T, y, x = C.step_response(SYS2, [i * 0.05 for i in range(201)])
    assert approx(y[-1], 0.5, 1e-4)
def test_impulse_response_decays():
    T, y, x = C.impulse_response(SYS, [i * 0.05 for i in range(41)])
    assert approx(y[0], 1.0) and y[-1] < 0.2
def test_feedback_pole():
    cl = C.feedback(SYS)
    assert approx(C.poles(cl)[0].real, -2.0) and approx(C.dcgain(cl)[0][0], 0.5)
def test_series_dcgain():
    s = C.series(SYS, SYS)
    assert approx(C.dcgain(s)[0][0], 1.0) and len(C.poles(s)) == 2
def test_parallel_dcgain():
    p = C.parallel(SYS, SYS)
    assert approx(C.dcgain(p)[0][0], 2.0)
def test_c2d_pole():
    d = C.c2d(SYS, 0.1)
    assert d.dt == 0.1 and approx(C.poles(d)[0].real, math.exp(-0.1), 1e-9)
def test_c2d_step_matches():
    d = C.c2d(SYS, 0.5)
    T, y, x = C.step_response(d, [0.0, 0.5, 1.0, 1.5])
    assert approx(y[1], 1 - math.exp(-0.5), 1e-9)
def test_tf_poles_zeros():
    g = C.tf([1.0, 3.0], [1.0, 3.0, 2.0])
    ps = sorted(g.poles(), key=lambda z: z.real)
    assert approx(ps[0].real, -2.0) and approx(ps[1].real, -1.0)
    assert approx(g.zeros()[0].real, -3.0)
def test_tf_dcgain_evalfr():
    g = C.tf([2.0], [1.0, 1.0])
    assert approx(g.dcgain(), 2.0)
    v = g.evalfr(0.0)[0][0]; assert approx(v.real, 2.0)
def test_tf2ss_matches():
    g = C.tf([1.0], [1.0, 3.0, 2.0])
    s = C.tf2ss(g)
    assert approx(C.dcgain(s)[0][0], 0.5)
    ps = sorted(C.poles(s), key=lambda z: z.real)
    assert approx(ps[0].real, -2.0) and approx(ps[1].real, -1.0)
def test_expm_diagonal():
    E = C.expm([[1.0, 0.0], [0.0, -1.0]])
    assert approx(E[0][0], math.e, 1e-9) and approx(E[1][1], 1 / math.e, 1e-9)
def test_solve_and_inv():
    X = C.solve([[2.0, 0.0], [0.0, 4.0]], [[2.0], [8.0]])
    assert approx(X[0][0], 1.0) and approx(X[1][0], 2.0)
    I = C.matmul([[2.0, 0.0], [0.0, 4.0]], C.inv([[2.0, 0.0], [0.0, 4.0]]))
    assert approx(I[0][0], 1.0) and approx(I[0][1], 0.0)
def test_call_stamps_ordered():
    C.step_response(SYS, [0.0, 0.1, 0.2])
    assert C.last_call_ordered() is True and len(C.last_call_stamps()) == 2
