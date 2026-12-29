import math
import ceressolverfield as C

XS = [0.0, 1.0, 2.0, 3.0, 4.0]
YS_LIN = [2.0 * x + 1.0 for x in XS]
YS_QUAD = [0.5 * x * x - x + 2.0 for x in XS]

def test_residuals_linear_zero_at_truth():
    assert C.residuals_linear([2.0, 1.0], XS, YS_LIN) == [0.0] * 5
def test_residuals_linear_known():
    assert C.residuals_linear([1.0, 0.0], [1.0, 2.0], [0.5, 0.5]) == [0.5, 1.5]
def test_residuals_quadratic_zero_at_truth():
    assert C.residuals_quadratic([0.5, -1.0, 2.0], XS, YS_QUAD) == [0.0] * 5
def test_cost_known():
    assert C.cost([3.0, 4.0]) == 12.5 and C.cost([0.0, 0.0]) == 0.0
def test_jacobian_linear():
    assert C.jacobian_linear([0.0, 0.0], [2.0, 3.0]) == [[2.0, 1.0], [3.0, 1.0]]
def test_jacobian_quadratic():
    assert C.jacobian_quadratic([0.0, 0.0, 0.0], [2.0]) == [[4.0, 2.0, 1.0]]
def test_huber_rho_regions():
    assert C.huber_rho(0.25, 1.0) == 0.25
    assert abs(C.huber_rho(4.0, 1.0) - 3.0) < 1e-15
def test_cauchy_rho():
    assert C.cauchy_rho(0.0, 1.0) == 0.0
    assert abs(C.cauchy_rho(math.e - 1.0, 1.0) - 1.0) < 1e-12
def test_robust_cost_below_plain_cost_with_outlier():
    res = [0.1, 0.1, 10.0]
    assert C.robust_cost(res, "huber", 1.0) < C.cost(res)
def test_normal_equations_undamped_is_jtj():
    A, g = C.normal_equations([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]], [1.0, 2.0, 3.0], 0.0)
    assert A == [[2.0, 1.0], [1.0, 2.0]] and g == [4.0, 5.0]
def test_solve_linear_recovers_parameters():
    out = C.solve("linear", XS, YS_LIN, [0.0, 0.0])
    assert abs(out["parameters"][0] - 2.0) < 1e-8 and abs(out["parameters"][1] - 1.0) < 1e-8
    assert out["final_cost"] < 1e-16 and out["final_cost"] <= out["initial_cost"]
def test_solve_quadratic_recovers_parameters():
    out = C.solve("quadratic", XS, YS_QUAD, [0.0, 0.0, 0.0])
    assert all(abs(a - b) < 1e-7 for a, b in zip(out["parameters"], [0.5, -1.0, 2.0]))
def test_solve_improves_noisy_fit():
    ys = [2.0 * x + 1.0 + (0.1 if i % 2 else -0.1) for i, x in enumerate(XS)]
    out = C.solve("linear", XS, ys, [0.0, 0.0])
    assert out["final_cost"] < out["initial_cost"]
    assert abs(out["parameters"][0] - 2.0) < 0.1
def test_problem_stats():
    s = C.problem_stats("linear", XS, 2)
    assert s == {"model": "linear", "residual_blocks": 5, "num_residuals": 5, "num_parameters": 2}
def test_call_stamps_ordered():
    C.solve("linear", XS, YS_LIN, [0.0, 0.0])
    assert C.last_call_ordered() is True and len(C.last_call_stamps()) == 2
