import math
import slycotfield as S

def approx(a, b, tol=1e-8): return abs(a - b) <= tol
def matapprox(A, B, tol=1e-8): return all(abs(a - b) <= tol for ra, rb in zip(A, B) for a, b in zip(ra, rb))

A1 = [[-1.0]]
A2 = [[-2.0, 0.0], [0.0, -3.0]]

def test_sb03md_scalar():
    X = S.sb03md(A1, [[-2.0]])
    assert approx(X[0][0], 1.0)
def test_sb03md_diagonal():
    X = S.sb03md(A2, [[-4.0, 0.0], [0.0, -6.0]])
    assert matapprox(X, [[1.0, 0.0], [0.0, 1.0]])
def test_sb03md_residual():
    A = [[-1.0, 1.0], [0.0, -2.0]]; C = [[-3.0, 0.5], [0.5, -4.0]]
    X = S.sb03md(A, C)
    R = S.matmul(S.transpose(A), X)
    R = S.matadd(R, S.matmul(X, A))
    assert matapprox(R, C, 1e-8)
def test_sb03od_scalar():
    X = S.sb03od([[0.5]], [[1.0]])
    assert approx(X[0][0], 1.0 / (1 - 0.25))
def test_sb03od_residual():
    A = [[0.5, 0.1], [0.0, 0.25]]; Q = [[1.0, 0.0], [0.0, 2.0]]
    X = S.sb03od(A, Q)
    R = S.matsub(X, S.matadd(S.matmul(S.matmul(A, X), S.transpose(A)), Q))
    assert matapprox(R, [[0.0, 0.0], [0.0, 0.0]], 1e-8)
def test_sb02md_scalar():
    X = S.sb02md([[-1.0]], [[1.0]], [[1.0]], [[1.0]])
    # -2X - X^2 + 1 = 0 -> X = sqrt(2)-1
    assert approx(X[0][0], math.sqrt(2) - 1, 1e-8)
def test_sb02md_residual():
    A = [[-2.0, 0.0], [0.0, -3.0]]; B = [[1.0], [1.0]]; Q = [[1.0, 0.0], [0.0, 1.0]]; R = [[1.0]]
    X = S.sb02md(A, B, Q, R)
    Sinv = S.matmul(S.matmul(B, S.inv(R)), S.transpose(B))
    res = S.matadd(S.matmul(S.transpose(A), X), S.matmul(X, A))
    res = S.matsub(res, S.matmul(S.matmul(X, Sinv), X))
    res = S.matadd(res, Q)
    assert matapprox(res, [[0.0, 0.0], [0.0, 0.0]], 1e-7)
    assert X[0][0] > 0 and X[1][1] > 0
def test_mb05md_zero():
    assert matapprox(S.mb05md([[0.0, 0.0], [0.0, 0.0]]), S.eye(2))
def test_mb05md_diagonal():
    E = S.mb05md([[1.0, 0.0], [0.0, -1.0]])
    assert approx(E[0][0], math.e) and approx(E[1][1], 1 / math.e)
def test_mb05md_delta_scaling():
    E = S.mb05md([[2.0]], 0.5)
    assert approx(E[0][0], math.e)
def test_tb05ad_dc():
    v = S.tb05ad([[-1.0]], [[1.0]], [[1.0]], 0.0)
    assert approx(v[0][0].real, 1.0) and approx(v[0][0].imag, 0.0)
def test_tb05ad_first_order():
    v = S.tb05ad([[-1.0]], [[1.0]], [[1.0]], 1.0)
    assert approx(v[0][0].real, 0.5) and approx(v[0][0].imag, -0.5)
def test_tf01md_sequence():
    y = S.tf01md([[0.5]], [[1.0]], [[1.0]], [[0.0]], [[1.0], [1.0], [1.0]])
    assert approx(y[0][0], 0.0) and approx(y[1][0], 1.0) and approx(y[2][0], 1.5)
def test_tf01md_feedthrough():
    y = S.tf01md([[0.0]], [[1.0]], [[1.0]], [[2.0]], [[3.0]])
    assert approx(y[0][0], 6.0)
def test_ab01nd_controllable():
    ncont, Cm = S.ab01nd([[0.0, 1.0], [-2.0, -3.0]], [[0.0], [1.0]])
    assert ncont == 2
def test_ab01nd_uncontrollable():
    ncont, Cm = S.ab01nd([[1.0, 0.0], [0.0, 2.0]], [[1.0], [0.0]])
    assert ncont == 1
def test_solve_inv_roundtrip():
    A = [[2.0, 1.0], [1.0, 3.0]]
    assert matapprox(S.matmul(A, S.inv(A)), S.eye(2), 1e-9)
def test_call_stamps_ordered():
    S.sb03md(A1, [[-2.0]])
    assert S.last_call_ordered() is True and len(S.last_call_stamps()) == 2
