import cvxpyfield as C

def approx(a, b, tol=1e-6): return abs(a - b) <= tol

def test_lp_min():
    x = C.Variable(1); prob = C.Problem(C.Minimize(x[0]), [x[0] >= 2])
    assert prob.solve() == "optimal" and approx(x.value[0], 2.0) and approx(prob.value, 2.0)
def test_lp_two_vars():
    x = C.Variable(2)
    prob = C.Problem(C.Minimize(x[0] + 2 * x[1]), [x[0] + x[1] >= 4, x[0] >= 0, x[1] >= 0])
    prob.solve(); assert approx(prob.value, 4.0) and prob.check()
def test_maximize():
    x = C.Variable(1); prob = C.Problem(C.Maximize(x[0]), [x[0] <= 5])
    prob.solve(); assert approx(prob.value, 5.0) and approx(x.value[0], 5.0)
def test_least_squares():
    x = C.Variable(2)
    prob = C.Problem(C.Minimize(C.sum_squares(C.matmul([[1, 0], [0, 1], [1, 1]], x) - [1, 2, 4])))
    prob.solve(); assert approx(x.value[0], 4/3, 1e-5) and approx(x.value[1], 7/3, 1e-5)
def test_sum_squares_scalar():
    x = C.Variable(1); prob = C.Problem(C.Minimize(C.sum_squares(x[0] - 3)))
    prob.solve(); assert approx(x.value[0], 3.0, 1e-5)
def test_quad_form():
    x = C.Variable(2)
    prob = C.Problem(C.Minimize(C.quad_form(x, [[2, 0], [0, 2]]) - 4 * x[0] - 4 * x[1]))
    prob.solve(); assert approx(x.value[0], 1.0, 1e-5) and approx(x.value[1], 1.0, 1e-5)
def test_equality_constraint():
    x = C.Variable(2)
    prob = C.Problem(C.Minimize(C.sum_squares(x)), [x[0] + x[1] == 2])
    prob.solve(); assert approx(x.value[0], 1.0, 1e-5) and approx(x.value[1], 1.0, 1e-5)
def test_parameter():
    p = C.Parameter(1, value=[3.0]); x = C.Variable(1)
    prob = C.Problem(C.Minimize(C.sum_squares(x[0] - p[0])))
    prob.solve(); assert approx(x.value[0], 3.0, 1e-5)
    p.value = [7.0]; prob.solve(); assert approx(x.value[0], 7.0, 1e-5)
def test_infeasible():
    x = C.Variable(1); prob = C.Problem(C.Minimize(x[0]), [x[0] >= 2, x[0] <= 1])
    assert prob.solve() == "infeasible" and prob.value is None
def test_sum_atom():
    x = C.Variable(3)
    prob = C.Problem(C.Minimize(C.sum(x)), [x[0] >= 1, x[1] >= 2, x[2] >= 3])
    prob.solve(); assert approx(prob.value, 6.0)
def test_indexing_and_slice():
    x = C.Variable(3)
    prob = C.Problem(C.Minimize(C.sum_squares(x[1:] - [10, 20]) + C.sum_squares(x[0] - 1)))
    prob.solve(); assert approx(x.value[0], 1.0, 1e-4) and approx(x.value[1], 10.0, 1e-4) and approx(x.value[2], 20.0, 1e-4)
def test_matmul_expression():
    x = C.Variable(2); e = C.matmul([[1, 2], [3, 4]], x)
    prob = C.Problem(C.Minimize(C.sum_squares(e - [5, 11])))
    prob.solve(); assert approx(x.value[0], 1.0, 1e-5) and approx(x.value[1], 2.0, 1e-5)
def test_scalar_multiply_and_divide():
    x = C.Variable(1); prob = C.Problem(C.Minimize((x[0] * 2) / 2), [x[0] >= 9])
    prob.solve(); assert approx(prob.value, 9.0)
def test_constraint_check():
    x = C.Variable(2)
    prob = C.Problem(C.Minimize(x[0] + x[1]), [x[0] + x[1] == 3, x[0] >= 0, x[1] >= 0])
    prob.solve(); assert prob.check() and approx(prob.value, 3.0)
def test_value_at():
    x = C.Variable(2); e = 2 * x[0] + 3 * x[1] + 1
    assert e.value_at({x.id: [4, 5]}) == [24.0]
def test_problem_digest_stable():
    x = C.Variable(1); p1 = C.Problem(C.Minimize(x[0]), [x[0] >= 1]); p2 = C.Problem(C.Minimize(x[0]), [x[0] >= 1])
    d = C.problem_digest(p1); assert len(d) == 64 and d == C.problem_digest(p2)
def test_solve_stamps_ordered():
    x = C.Variable(1); C.Problem(C.Minimize(x[0]), [x[0] >= 1]).solve()
    assert C.last_solve_ordered() is True and len(C.last_solve_stamps()) == 2
def test_negative_index():
    x = C.Variable(3); prob = C.Problem(C.Minimize(C.sum_squares(x[-1] - 4)))
    prob.solve(); assert approx(x.value[2], 4.0, 1e-5)
def test_constant_expression():
    e = C.Constant([1, 2, 3]) + 1
    assert e.const == [2.0, 3.0, 4.0]
def test_maximize_quadratic_concave():
    x = C.Variable(1); prob = C.Problem(C.Maximize(-C.sum_squares(x[0] - 2)))
    prob.solve(); assert approx(x.value[0], 2.0, 1e-5) and approx(prob.value, 0.0, 1e-5)
