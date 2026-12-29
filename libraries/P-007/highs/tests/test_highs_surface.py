import highsfield as H

def approx(a, b, tol=1e-6): return abs(a - b) <= tol

def test_simple_lp():
    h = H.Highs(); x = h.addVar(0, H.INF); y = h.addVar(0, H.INF)
    h.addConstr([1, 1], 1, 1); h.setObjective([1, 2], sense=1)
    assert h.solve() == "Optimal" and approx(h.getObjectiveValue(), 1.0)
    assert approx(h.getValue(x), 1.0) and approx(h.getValue(y), 0.0)
def test_maximize():
    h = H.Highs(); h.addVars(2, 0, H.INF)
    h.addConstr([1, 1], -H.INF, 4); h.setObjective([3, 2], sense=-1)
    h.solve(); assert approx(h.getObjectiveValue(), 12.0)
def test_row_bounds():
    h = H.Highs(); h.addVar(0, 10)
    h.addConstr([1], 2, 5); h.setObjective([1])
    h.solve(); assert approx(h.getObjectiveValue(), 2.0)
def test_equality_row():
    h = H.Highs(); h.addVars(2, 0, H.INF)
    h.addConstr([2, 1], 6, 6); h.setObjective([1, 1])
    h.solve(); assert approx(h.getObjectiveValue(), 3.0)
def test_infeasible():
    h = H.Highs(); h.addVar(0, 1); h.addConstr([1], 5, H.INF); h.setObjective([1])
    assert h.solve() == "Infeasible" and h.modelStatus() == H.kHighsModelStatusInfeasible and h.getSolution() is None
def test_status_code_optimal():
    h = H.Highs(); h.addVar(0, 3); h.setObjective([1])
    h.solve(); assert h.modelStatus() == H.kHighsModelStatusOptimal == 7 and h.getModelStatus() == "Optimal"
def test_mip():
    h = H.Highs(); a = h.addVar(0, 10); b = h.addVar(0, 10)
    h.setInteger(a); h.setInteger(b)
    h.addConstr([2, 3], -H.INF, 14); h.setObjective([3, 4], sense=-1)
    h.solve(); sol = h.getSolution()
    assert all(abs(v - round(v)) < 1e-9 for v in sol) and approx(h.getObjectiveValue(), 21.0)
def test_change_col_integrality():
    h = H.Highs(); a = h.addVar(0, 5); h.changeColIntegrality(a, "integer")
    h.addConstr([1], -H.INF, 3.5); h.setObjective([1], sense=-1)
    h.solve(); assert approx(h.getValue(a), 3.0)
def test_dict_coeffs():
    h = H.Highs(); h.addVars(3, 0, H.INF)
    h.addConstr({0: 1, 2: 1}, 4, H.INF); h.setObjective({0: 1, 1: 1, 2: 1})
    h.solve(); assert approx(h.getObjectiveValue(), 4.0)
def test_objective_offset():
    h = H.Highs(); h.addVar(1, 5); h.setObjective([2], sense=1, offset=10)
    h.solve(); assert approx(h.getObjectiveValue(), 12.0)
def test_counts():
    h = H.Highs(); h.addVars(3); h.addConstr([1, 1, 1], 0, 9); h.addConstr([1, 0, 0], 0, 9)
    assert h.numCol() == 3 and h.numRow() == 2
def test_options_roundtrip():
    h = H.Highs(); assert h.setOptionValue("presolve", "on") is True and h.getOptionValue("presolve") == "on"
def test_upper_bounds_bind():
    h = H.Highs(); h.addVar(0, 2); h.addVar(0, 2); h.setObjective([1, 1], sense=-1)
    h.solve(); assert approx(h.getObjectiveValue(), 4.0)
def test_solution_copy():
    h = H.Highs(); h.addVar(0, 5); h.setObjective([1]); h.solve()
    s = h.getSolution(); s[0] = 99; assert h.getSolution()[0] != 99
def test_model_digest_stable():
    def build():
        h = H.Highs(); h.addVars(2, 0, 9); h.addConstr([1, 1], 0, 5); h.setObjective([1, 2]); return h
    assert H.model_digest(build()) == H.model_digest(build()) and len(H.model_digest(build())) == 64
def test_solve_stamps_ordered():
    h = H.Highs(); h.addVar(0, 5); h.setObjective([1]); h.solve()
    assert H.last_solve_ordered() is True and len(H.last_solve_stamps()) == 2
def test_zero_objective():
    h = H.Highs(); h.addVar(0, 5); h.setObjective([0]); h.solve()
    assert h.getModelStatus() == "Optimal" and approx(h.getObjectiveValue(), 0.0)
def test_negative_lower_bound():
    h = H.Highs(); h.addVar(-5, 5); h.setObjective([1]); h.solve()
    assert approx(h.getObjectiveValue(), -5.0)
