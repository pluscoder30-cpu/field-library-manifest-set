import claspfield as C

def test_fact_only():
    assert C.solve("a.") == [["a"]]
def test_rule_chain():
    assert C.solve("a. b :- a. c :- b.") == [["a", "b", "c"]]
def test_no_answer_set():
    assert C.solve("a :- not a.") == []
    assert C.satisfiable("a :- not a.") is False
def test_default_negation():
    prog = "bird. flies :- bird, not penguin."
    assert C.solve(prog) == [["bird", "flies"]]
def test_negation_blocks():
    prog = "bird. penguin. flies :- bird, not penguin."
    assert C.solve(prog) == [["bird", "penguin"]]
def test_choice_two_models():
    models = C.solve("{a; b}.")
    assert models == [[], ["a"], ["a", "b"], ["b"]] or sorted(map(tuple, models)) == sorted([(), ("a",), ("b",), ("a", "b")])
    assert C.count_models("{a; b}.") == 4
def test_choice_with_constraint():
    models = C.solve("{a; b}. :- a, b.")
    assert sorted(map(tuple, models)) == sorted([(), ("a",), ("b",)])
def test_constraint_eliminates():
    assert C.solve("a. :- a.") == []
def test_choice_body():
    models = C.solve("go. {stop} :- go.")
    assert sorted(map(tuple, models)) == sorted([("go",), ("go", "stop")])
def test_mutual_negation_two_models():
    models = C.solve("a :- not b. b :- not a.")
    assert sorted(map(tuple, models)) == sorted([("a",), ("b",)])
def test_parse_program():
    prog = C.parse_program("a. b :- a, not c. {d; e}. :- d, e.")
    assert prog["facts"] == ["a"] and len(prog["rules"]) == 1
    assert len(prog["choices"]) == 1 and len(prog["constraints"]) == 1
    assert prog["atoms"] == ["a", "b", "c", "d", "e"]
def test_solve_first():
    assert C.solve_first("a. b :- a.") == ["a", "b"]
    assert C.solve_first("a :- not a.") is None
def test_unfounded_not_derived():
    # a only supported by itself: not an answer set member.
    assert C.solve("a :- a.") == [[]]
def test_stamps_ordered():
    C.solve("a.")
    assert C.last_call_ordered() is True and len(C.last_call_stamps()) == 2
