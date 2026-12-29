import chocofield as ch

def test_arithm_solve():
    m = ch.Model("m"); x = m.int_var("x", 0, 10); y = m.int_var("y", 0, 10)
    m.arithm(x, "+", y, "=", 7).post()
    m.arithm(x, ">", y).post()
    s = m.get_solver()
    assert s.solve() is True
    assert x.get_value() + y.get_value() == 7 and x.get_value() > y.get_value()
def test_unsat():
    m = ch.Model(); x = m.int_var("x", 0, 3)
    m.arithm(x, ">", 5).post()
    assert m.get_solver().solve() is False
def test_all_different():
    m = ch.Model(); xs = m.int_var_array("x", 3, 1, 3)
    m.all_different(xs).post()
    assert m.get_solver().solve() is True
    assert sorted(v.get_value() for v in xs) == [1, 2, 3]
def test_sum_constraint():
    m = ch.Model(); xs = m.int_var_array("x", 3, 0, 5)
    m.sum(xs, "=", 6).post(); m.arithm(xs[0], "=", 1).post()
    assert m.get_solver().solve() is True
    assert sum(v.get_value() for v in xs) == 6
def test_enumerated_domain():
    m = ch.Model(); x = m.int_var("x", [2, 4, 6])
    m.arithm(x, ">", 3).post()
    assert m.get_solver().solve() is True and x.get_value() in (4, 6)
def test_find_all_solutions():
    m = ch.Model(); x = m.int_var("x", 0, 2); y = m.int_var("y", 0, 2)
    m.arithm(x, "<", y).post()
    s = m.get_solver(); sols = s.find_all_solutions()
    assert len(sols) == 3 and s.get_solution_count() == 3
    assert all(sol.get_int_val(x) < sol.get_int_val(y) for sol in sols)
def test_objective_max():
    m = ch.Model(); x = m.int_var("x", 0, 10); y = m.int_var("y", 0, 10)
    m.arithm(2 * x + 3 * y, "<=", 14).post()
    m.set_objective(ch.MAX, 3 * x + 4 * y)
    s = m.get_solver()
    assert s.solve() is True and s.get_objective_value() == 21
def test_bool_var():
    m = ch.Model(); b = m.bool_var("b"); x = m.int_var("x", 0, 10)
    m.arithm(b, "=", 1).post(); m.arithm(x, "=", 5).post()
    assert m.get_solver().solve() is True and b.get_value() == 1
def test_count():
    m = ch.Model(); xs = m.int_var_array("x", 4, 0, 2); occ = m.int_var("occ", 0, 4)
    m.count(2, xs, "=", occ).post(); m.arithm(occ, "=", 2).post(); m.arithm(xs[0], "=", 2).post()
    assert m.get_solver().solve() is True
    assert sum(1 for v in xs if v.get_value() == 2) == 2
def test_element():
    m = ch.Model(); idx = m.int_var("i", 0, 2); r = m.int_var("r", 0, 100)
    m.element(r, [10, 20, 30], idx).post(); m.arithm(idx, "=", 1).post()
    assert m.get_solver().solve() is True and r.get_value() == 20
def test_times():
    m = ch.Model(); x = m.int_var("x", 0, 9); y = m.int_var("y", 0, 9); z = m.int_var("z", 0, 81)
    m.times(x, y, z).post(); m.arithm(x, "=", 6).post(); m.arithm(z, "=", 42).post()
    assert m.get_solver().solve() is True and y.get_value() == 7
def test_distance():
    m = ch.Model(); x = m.int_var("x", 0, 10); y = m.int_var("y", 0, 10)
    m.distance(x, y, "=", 3).post(); m.arithm(x, "=", 8).post()
    assert m.get_solver().solve() is True and abs(x.get_value() - y.get_value()) == 3
def test_min_max():
    m = ch.Model(); xs = m.int_var_array("x", 3, 0, 9)
    lo = m.int_var("lo", 0, 9); hi = m.int_var("hi", 0, 9)
    m.min(lo, xs).post(); m.max(hi, xs).post()
    m.arithm(xs[0], "=", 4).post(); m.arithm(xs[1], "=", 2).post(); m.arithm(xs[2], "=", 7).post()
    assert m.get_solver().solve() is True and lo.get_value() == 2 and hi.get_value() == 7
def test_stamps_ordered():
    m = ch.Model(); x = m.int_var("x", 0, 1)
    m.arithm(x, "=", 1).post(); m.get_solver().solve()
    assert ch.last_call_ordered() is True and len(ch.last_call_stamps()) == 2
