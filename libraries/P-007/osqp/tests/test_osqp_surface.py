import osqpfield as O

def approx(a, b, tol=1e-6): return abs(a - b) <= tol

def docs_example():
    m = O.OSQP()
    m.setup(P=[[4, 1], [1, 2]], q=[1, 1], A=[[1, 1], [1, 0], [0, 1]], l=[1, 0, 0], u=[1, 0.7, 0.7])
    return m

def test_docs_example():
    res = docs_example().solve()
    assert res.info.status == "solved" and res.info.status_val == O.OSQP_SOLVED
    assert approx(res.x[0], 0.3, 1e-6) and approx(res.x[1], 0.7, 1e-6)
def test_docs_example_obj():
    res = docs_example().solve()
    expected = 0.5 * (4 * 0.09 + 2 * 0.3 * 0.7 + 2 * 0.49) + 0.3 + 0.7
    assert approx(res.info.obj_val, expected, 1e-6)
def test_unconstrained():
    m = O.OSQP(); m.setup(P=[[2, 0], [0, 2]], q=[-2, -4])
    res = m.solve(); assert approx(res.x[0], 1.0) and approx(res.x[1], 2.0) and res.y == []
def test_lower_bound_dual():
    m = O.OSQP(); m.setup(P=[[2]], q=[0], A=[[1]], l=[1], u=[O.INF])
    res = m.solve(); assert approx(res.x[0], 1.0) and approx(res.y[0], -2.0)
def test_upper_bound_dual():
    m = O.OSQP(); m.setup(P=[[2]], q=[-6], A=[[1]], l=[-O.INF], u=[1])
    res = m.solve(); assert approx(res.x[0], 1.0) and approx(res.y[0], 4.0)
def test_primal_infeasible():
    m = O.OSQP(); m.setup(P=[[1]], q=[0], A=[[1]], l=[2], u=[1])
    res = m.solve()
    assert res.info.status == "primal infeasible" and res.info.status_val == O.OSQP_PRIMAL_INFEASIBLE and res.x is None
def test_equality_row():
    m = O.OSQP(); m.setup(P=[[2, 0], [0, 2]], q=[0, 0], A=[[1, 1]], l=[1], u=[1])
    res = m.solve(); assert approx(res.x[0], 0.5) and approx(res.x[1], 0.5)
def test_residuals_small():
    res = docs_example().solve()
    assert res.info.pri_res <= 1e-6 and res.info.dua_res <= 1e-5
def test_settings_defaults_and_update():
    m = O.OSQP(); m.setup(P=[[1]], q=[0], eps_abs=1e-5, verbose=False)
    s = m.get_settings(); assert s["eps_abs"] == 1e-5 and s["max_iter"] == 4000
    m.update_settings(max_iter=100); assert m.get_settings()["max_iter"] == 100
def test_unknown_setting_rejected():
    m = O.OSQP()
    try: m.setup(P=[[1]], q=[0], not_a_setting=1); assert False
    except ValueError: pass
def test_warm_start_then_solve():
    m = docs_example(); m.warm_start(x=[0.3, 0.7], y=[0.0, 0.0, 0.0])
    res = m.solve(); assert approx(res.x[0], 0.3) and approx(res.x[1], 0.7)
def test_update_q():
    m = O.OSQP(); m.setup(P=[[2]], q=[0], A=[[1]], l=[0], u=[10])
    r1 = m.solve(); assert approx(r1.x[0], 0.0)
    m.update(q=[-4]); r2 = m.solve(); assert approx(r2.x[0], 2.0)
def test_update_bounds():
    m = O.OSQP(); m.setup(P=[[2]], q=[-6], A=[[1]], l=[0], u=[10])
    m.solve(); m.update(u=[1.5]); res = m.solve(); assert approx(res.x[0], 1.5)
def test_setup_returns_self():
    m = O.OSQP(); assert m.setup(P=[[1]], q=[0]) is m
def test_problem_digest_stable():
    a = docs_example(); b = docs_example()
    assert O.problem_digest(a) == O.problem_digest(b) and len(O.problem_digest(a)) == 64
def test_solve_stamps_ordered():
    docs_example().solve()
    assert O.last_solve_ordered() is True and len(O.last_solve_stamps()) == 2
def test_status_constants():
    assert (O.OSQP_SOLVED, O.OSQP_PRIMAL_INFEASIBLE, O.OSQP_DUAL_INFEASIBLE) == (1, 3, 4)
def test_no_constraints_zero_q():
    m = O.OSQP(); m.setup(P=[[0]], q=[0])
    res = m.solve(); assert res.info.status == "solved" and approx(res.x[0], 0.0)
def test_dual_infeasible_unbounded():
    m = O.OSQP(); m.setup(P=[[0]], q=[-1])
    res = m.solve(); assert res.info.status == "dual infeasible"
def test_solve_before_setup():
    m = O.OSQP()
    try: m.solve(); assert False
    except ValueError: pass
