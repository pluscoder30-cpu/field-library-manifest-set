import cadicalfield as C

def check_model(clauses, model):
    assign = {abs(l): l > 0 for l in model}
    return all(any(assign.get(abs(l)) == (l > 0) for l in cl) for cl in clauses)

def test_sat_simple():
    s = C.Solver(); s.add_clause([1, 2]); s.add_clause([-1, 3])
    assert s.solve() == C.SATISFIABLE
    assert check_model([[1, 2], [-1, 3]], s.model())
def test_unsat_pair():
    s = C.Solver(); s.add_clause([1]); s.add_clause([-1])
    assert s.solve() == C.UNSATISFIABLE and s.model() is None
def test_unit_propagation():
    s = C.Solver(); s.add_clause([1]); s.add_clause([-1, 2]); s.add_clause([-2, 3])
    assert s.solve() == C.SATISFIABLE
    assert s.val(1) is True and s.val(2) is True and s.val(3) is True
    assert s.val(-3) is False
def test_empty_formula_sat():
    s = C.Solver(); assert s.solve() == C.SATISFIABLE and s.model() == []
def test_empty_clause_unsat():
    s = C.Solver(); s.add_clause([]); assert s.solve() == C.UNSATISFIABLE
def test_dimacs_parse():
    n, clauses = C.parse_dimacs("c demo\np cnf 3 2\n1 -2 0\n2 3 0\n")
    assert n == 3 and clauses == [[1, -2], [2, 3]]
def test_solve_dimacs():
    ok, model = C.solve_dimacs("p cnf 2 2\n1 2 0\n-1 2 0\n")
    assert ok is True and model[1] == 2
def test_pigeonhole_3_into_2_unsat():
    # var(p,h): p in 0..2, h in 0..1 -> x = p*2+h+1
    def x(p, h): return p * 2 + h + 1
    s = C.Solver()
    for p in range(3): s.add_clause([x(p, 0), x(p, 1)])
    for h in range(2):
        for p in range(3):
            for q in range(p + 1, 3): s.add_clause([-x(p, h), -x(q, h)])
    assert s.solve() == C.UNSATISFIABLE
def test_assumptions_sat():
    s = C.Solver(); s.add_clause([1, 2])
    assert s.solve([-2]) == C.SATISFIABLE and s.val(1) is True
def test_assumptions_unsat_and_failed():
    s = C.Solver(); s.add_clause([1]); s.add_clause([2])
    assert s.solve([-1, 2]) == C.UNSATISFIABLE
    assert s.failed(-1) is True and s.failed(2) is False
def test_incremental_resolve():
    s = C.Solver(); s.add_clause([1, 2])
    assert s.solve() == C.SATISFIABLE
    first = s.model()
    s.add_clause([-l for l in first[:1]] + [-first[1]])
    assert s.solve() in (C.SATISFIABLE, C.UNSATISFIABLE)
def test_counts():
    s = C.Solver(); s.add_clause([1, 2]); s.add_clause([-1, 2])
    assert s.num_variables() == 2 and s.num_clauses() == 2
def test_stats_counters_run():
    s = C.Solver(); s.add_clause([1, 2]); s.add_clause([-1, -2]); s.add_clause([1, -2])
    assert s.solve() == C.SATISFIABLE
    assert s.decisions() >= 1
def test_solve_stamps_ordered():
    s = C.Solver(); s.add_clause([1])
    s.solve()
    assert C.last_call_ordered() is True and len(C.last_call_stamps()) == 2
