import ortoolsfield as O

def approx(a, b, tol=1e-6): return abs(a - b) <= tol

def test_linear_lp():
    s = O.Solver.CreateSolver("GLOP")
    x = s.NumVar(0, O.INF, "x"); y = s.NumVar(0, O.INF, "y")
    s.Add(x + y <= 4); s.Maximize(3 * x + 2 * y)
    assert s.Solve() == O.OPTIMAL and approx(s.Objective().Value(), 12.0) and approx(x.solution_value(), 4.0)
def test_linear_minimize():
    s = O.Solver.CreateSolver("GLOP")
    x = s.NumVar(0, O.INF, "x"); y = s.NumVar(0, O.INF, "y")
    s.Add(x + y >= 4); s.Minimize(x + 2 * y)
    s.Solve(); assert approx(s.Objective().Value(), 4.0)
def test_linear_equality():
    s = O.Solver.CreateSolver("GLOP")
    x = s.NumVar(0, O.INF, "x"); y = s.NumVar(0, O.INF, "y")
    s.Add(2 * x + y == 6); s.Minimize(x + y)
    s.Solve(); assert approx(s.Objective().Value(), 3.0)
def test_linear_infeasible():
    s = O.Solver.CreateSolver("GLOP")
    x = s.NumVar(0, 1, "x"); s.Add(x >= 5); s.Minimize(x)
    assert s.Solve() == O.INFEASIBLE
def test_mip():
    s = O.Solver.CreateSolver("SCIP")
    a = s.IntVar(0, 10, "a"); b = s.IntVar(0, 10, "b")
    s.Add(2 * a + 3 * b <= 14); s.Maximize(3 * a + 4 * b)
    assert s.Solve() == O.OPTIMAL and approx(s.Objective().Value(), 21.0)
    assert a.solution_value() == int(a.solution_value())
def test_linear_expression_arithmetic():
    s = O.Solver.CreateSolver("GLOP")
    x = s.NumVar(0, O.INF, "x")
    s.Add((2 * x) / 2 >= 3); s.Minimize(x)
    s.Solve(); assert approx(x.solution_value(), 3.0)
def test_cp_basic():
    m = O.CpModel(); x = m.NewIntVar(0, 10, "x"); y = m.NewIntVar(0, 10, "y")
    m.Add(x + y == 7); m.Maximize(x + 2 * y)
    solver = O.CpSolver(); assert solver.Solve(m) == O.CP_OPTIMAL
    assert solver.Value(x) + 2 * solver.Value(y) == 14 and solver.ObjectiveValue() == 14.0
def test_cp_all_different():
    m = O.CpModel(); vs = [m.NewIntVar(1, 3, f"v{i}") for i in range(3)]
    m.AddAllDifferent(vs)
    solver = O.CpSolver(); assert solver.Solve(m) == O.CP_FEASIBLE
    vals = [solver.Value(v) for v in vs]; assert len(set(vals)) == 3
def test_cp_infeasible():
    m = O.CpModel(); x = m.NewIntVar(0, 2, "x"); m.Add(x >= 5)
    solver = O.CpSolver(); assert solver.Solve(m) == O.CP_INFEASIBLE
def test_cp_bool():
    m = O.CpModel(); a = m.NewBoolVar("a"); b = m.NewBoolVar("b")
    m.Add(a + b == 1); m.Maximize(2 * a + b)
    solver = O.CpSolver(); solver.Solve(m)
    assert solver.BooleanValue(a) is True and solver.BooleanValue(b) is False
def test_cp_minimize():
    m = O.CpModel(); x = m.NewIntVar(0, 10, "x"); y = m.NewIntVar(0, 10, "y")
    m.Add(x + y >= 5); m.Minimize(x + y)
    solver = O.CpSolver(); solver.Solve(m); assert solver.ObjectiveValue() == 5.0
def test_cp_scheduling_like():
    m = O.CpModel(); s1 = m.NewIntVar(0, 5, "s1"); s2 = m.NewIntVar(0, 5, "s2")
    m.Add(s2 >= s1 + 2); m.Add(s1 >= 1); m.Minimize(s2)
    solver = O.CpSolver(); solver.Solve(m)
    assert solver.Value(s1) == 1 and solver.Value(s2) == 3
def test_surface_digest_stable():
    assert O.surface_digest() == O.surface_digest() and len(O.surface_digest()) == 64
def test_solve_stamps_ordered():
    s = O.Solver.CreateSolver("GLOP"); x = s.NumVar(0, 5, "x"); s.Minimize(x); s.Solve()
    assert O.last_solve_ordered() is True and len(O.last_solve_stamps()) == 2
def test_cp_stamps_ordered():
    m = O.CpModel(); x = m.NewIntVar(0, 3, "x"); m.Add(x >= 1)
    O.CpSolver().Solve(m)
    assert O.last_solve_ordered() is True
def test_status_constants():
    assert (O.OPTIMAL, O.INFEASIBLE, O.NOT_SOLVED) == (0, 2, 6)
    assert (O.CP_FEASIBLE, O.CP_INFEASIBLE, O.CP_OPTIMAL) == (2, 3, 4)
def test_numvar_bounds_bind():
    s = O.Solver.CreateSolver("GLOP")
    x = s.NumVar(0, 2, "x"); y = s.NumVar(0, 2, "y"); s.Maximize(x + y)
    s.Solve(); assert approx(s.Objective().Value(), 4.0)
def test_cp_weighted():
    m = O.CpModel(); x = m.NewIntVar(0, 4, "x"); y = m.NewIntVar(0, 4, "y")
    m.Add(x + y <= 5); m.Maximize(3 * x + y)
    solver = O.CpSolver(); solver.Solve(m); assert solver.ObjectiveValue() == 13.0
