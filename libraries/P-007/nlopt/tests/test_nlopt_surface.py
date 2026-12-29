import nloptfield as N

def approx(a, b, tol=1e-4): return abs(a - b) <= tol

def quad2(x): return (x[0] - 3) ** 2 + (x[1] + 1) ** 2

def test_quadratic_2d():
    o = N.Opt(N.LN_NELDERMEAD, 2); o.set_min_objective(quad2); o.set_xtol_rel(1e-10)
    x = o.optimize([0.0, 0.0])
    assert approx(x[0], 3.0, 1e-4) and approx(x[1], -1.0, 1e-4) and approx(o.last_optimum_value(), 0.0, 1e-6)
def test_result_code_xtol():
    o = N.Opt(N.LN_NELDERMEAD, 2); o.set_min_objective(quad2); o.set_xtol_rel(1e-8)
    o.optimize([0.0, 0.0]); assert o.last_optimize_result() == N.XTOL_REACHED
def test_maximize():
    o = N.Opt(N.LN_SBPLX, 1); o.set_max_objective(lambda x: -((x[0] - 2) ** 2) + 5); o.set_xtol_rel(1e-10)
    x = o.optimize([0.0]); assert approx(x[0], 2.0, 1e-4) and approx(o.last_optimum_value(), 5.0, 1e-6)
def test_bounds():
    o = N.Opt(N.LN_NELDERMEAD, 1); o.set_min_objective(lambda x: (x[0] - 10) ** 2)
    o.set_lower_bounds([0.0]); o.set_upper_bounds([4.0]); o.set_xtol_rel(1e-10)
    x = o.optimize([1.0]); assert approx(x[0], 4.0, 1e-4)
def test_scalar_bounds_form():
    o = N.Opt(N.LN_NELDERMEAD, 2); o.set_lower_bounds(-5.0); o.set_upper_bounds(5.0)
    assert o.get_lower_bounds() == [-5.0, -5.0] and o.get_upper_bounds() == [5.0, 5.0]
def test_inequality_constraint():
    o = N.Opt(N.LN_COBYLA, 2); o.set_min_objective(lambda x: x[0] + x[1])
    o.add_inequality_constraint(lambda x: 1.0 - x[0] - x[1])
    o.set_lower_bounds([0.0, 0.0]); o.set_xtol_rel(1e-9)
    x = o.optimize([0.5, 0.5]); assert approx(x[0] + x[1], 1.0, 1e-3)
def test_equality_constraint():
    o = N.Opt(N.LN_COBYLA, 2); o.set_min_objective(lambda x: x[0] ** 2 + x[1] ** 2)
    o.add_equality_constraint(lambda x: x[0] + x[1] - 2.0)
    o.set_xtol_rel(1e-9)
    x = o.optimize([0.0, 0.0]); assert approx(x[0], 1.0, 1e-2) and approx(x[1], 1.0, 1e-2)
def test_remove_constraints():
    o = N.Opt(N.LN_NELDERMEAD, 1); o.set_min_objective(lambda x: (x[0] - 1) ** 2)
    o.add_inequality_constraint(lambda x: x[0] - 0.5); o.remove_inequality_constraints(); o.set_xtol_rel(1e-10)
    x = o.optimize([3.0]); assert approx(x[0], 1.0, 1e-4)
def test_maxeval_code():
    o = N.Opt(N.LN_NELDERMEAD, 2); o.set_min_objective(quad2); o.set_maxeval(5); o.set_xtol_rel(0.0)
    o.optimize([0.0, 0.0]); assert o.last_optimize_result() == N.MAXEVAL_REACHED and o.get_numevals() >= 5
def test_stopval():
    o = N.Opt(N.LN_NELDERMEAD, 1); o.set_min_objective(lambda x: (x[0] - 3) ** 2)
    o.set_stopval(0.5); o.set_xtol_rel(1e-12)
    o.optimize([0.0]); assert o.last_optimize_result() == N.STOPVAL_REACHED
def test_algorithm_name_and_dimension():
    o = N.Opt(N.LN_BOBYQA, 3)
    assert o.get_algorithm() == N.LN_BOBYQA and o.get_algorithm_name() == "LN_BOBYQA" and o.get_dimension() == 3
def test_invalid_algorithm():
    try: N.Opt(999, 2); assert False
    except ValueError: pass
def test_rosenbrock():
    o = N.Opt(N.LN_NELDERMEAD, 2)
    o.set_min_objective(lambda x: (1 - x[0]) ** 2 + 100 * (x[1] - x[0] ** 2) ** 2)
    o.set_xtol_rel(1e-9); o.set_maxeval(20000)
    x = o.optimize([-1.0, 1.0]); assert approx(x[0], 1.0, 1e-2) and approx(x[1], 1.0, 1e-2)
def test_initial_step_set():
    o = N.Opt(N.LN_NELDERMEAD, 1); o.set_min_objective(lambda x: (x[0] + 4) ** 2)
    o.set_initial_step([1.0]); o.set_xtol_rel(1e-10)
    x = o.optimize([0.0]); assert approx(x[0], -4.0, 1e-4)
def test_xtol_roundtrip():
    o = N.Opt(N.LN_PRAXIS, 1); o.set_xtol_rel(1e-7); assert o.get_xtol_rel() == 1e-7
    o.set_maxeval(123); assert o.get_maxeval() == 123
def test_opt_digest_stable():
    a = N.Opt(N.LN_NELDERMEAD, 2); b = N.Opt(N.LN_NELDERMEAD, 2)
    assert N.opt_digest(a) == N.opt_digest(b) and len(N.opt_digest(a)) == 64
def test_optimize_stamps_ordered():
    o = N.Opt(N.LN_NELDERMEAD, 1); o.set_min_objective(lambda x: (x[0] - 1) ** 2); o.set_xtol_rel(1e-8)
    o.optimize([0.0]); assert N.last_optimize_ordered() is True and len(N.last_optimize_stamps()) == 2
def test_dimension_mismatch():
    o = N.Opt(N.LN_NELDERMEAD, 2); o.set_min_objective(quad2)
    try: o.optimize([1.0]); assert False
    except ValueError: pass
