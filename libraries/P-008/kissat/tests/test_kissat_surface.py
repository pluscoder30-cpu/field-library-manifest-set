import kissatfield as K

DIMACS = "c demo\np cnf 3 3\n1 2 0\n-1 3 0\n-2 -3 0\n"

def test_parse_dimacs():
    n, cl = K.parse_dimacs(DIMACS)
    assert n == 3 and cl == [[1, 2], [-1, 3], [-2, -3]]
def test_dimacs_roundtrip():
    n, cl = K.parse_dimacs(DIMACS)
    assert K.dimacs_string(n, cl) == "p cnf 3 3\n1 2 0\n-1 3 0\n-2 -3 0\n"
def test_clause_status_satisfied():
    assert K.clause_status([1, 2], [0, 1, -1]) == "satisfied"
def test_clause_status_negative_literal():
    assert K.clause_status([-1], [0, -1]) == "satisfied"
def test_clause_status_conflicting():
    assert K.clause_status([1, 2], [0, -1, -1]) == "conflicting"
def test_clause_status_unit():
    assert K.clause_status([1, 2], [0, 0, -1]) == "unit:1"
def test_clause_status_unresolved():
    assert K.clause_status([1, 2], [0, 0, 0]) == "unresolved"
def test_unit_propagate_chain():
    a, conflict = K.unit_propagate([[1], [-1, 2], [-2, 3]], [0, 0, 0, 0])
    assert not conflict and a == [0, 1, 1, 1]
def test_unit_propagate_conflict():
    a, conflict = K.unit_propagate([[1], [-1]], [0, 0])
    assert conflict
def test_evaluate():
    assert K.evaluate([[1, 2], [-1]], [0, -1, 1]) is True
    assert K.evaluate([[1]], [0, -1]) is False
def test_simplify():
    assert K.simplify([[1, 2], [-1, 3]], [0, 1, 0, 0]) == [[3]]
def test_solve_sat_model_satisfies():
    status, model = K.solve([[1, 2], [-1, 3], [-2, -3]], 3)
    assert status == "SAT"
    assert K.evaluate([[1, 2], [-1, 3], [-2, -3]], [0] + model) is True
def test_solve_unsat():
    status, model = K.solve([[1], [-1]], 1)
    assert status == "UNSAT" and model is None
def test_solve_unsat_pigeonhole_2_1():
    # 2 pigeons, 1 hole: (x1) (x2) (-x1 -x2)
    status, _ = K.solve([[1], [2], [-1, -2]], 2)
    assert status == "UNSAT"
def test_count_solutions():
    assert K.count_solutions([[1, 2]], 2) == 3
    assert K.count_solutions([[1], [2]], 2) == 1
def test_formula_stats():
    s = K.formula_stats([[1, 2], [-1, 3], [-2]], 3)
    assert s == {"variables": 3, "clauses": 3, "literals": 5, "max_clause_length": 2}
def test_call_stamps_ordered():
    K.solve([[1]], 1)
    assert K.last_call_ordered() is True and len(K.last_call_stamps()) == 2
