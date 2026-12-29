
import kanrenfield as K
V=K.var
def test_unify_scalar(): assert K.unify(3, V("x"))=={"x":3}
def test_unify_fail(): assert K.unify(3, 4) is None
def test_unify_same_var(): assert K.unify(V("x"), V("x"))=={}
def test_walk_chain():
    s=K.unify(V("x"), V("y")); s=K.unify(V("y"), 7, s); assert K.walk(V("x"), s)==7
def test_walk_steps():
    s=K.unify(V("x"), V("y")); s=K.unify(V("y"), 7, s); assert K.walk_steps(V("x"), s)==2
def test_occurs_true(): assert K.occurs_check("x", [1, V("x")], {}) is True
def test_occurs_false(): assert K.occurs_check("x", [1, V("y")], {}) is False
def test_unify_list(): assert K.unify([1, V("x")], [1, 9])=={"x":9}
def test_unify_list_len_fail(): assert K.unify([1], [1, 2]) is None
def test_apply_subst(): assert K.apply_subst([V("x"), 2], {"x":5})==[5, 2]
def test_subst_size(): assert K.substitution_size(K.unify([V("a"), V("b")], [1, 2]))==2
def test_run_eq(): assert K.run(0, "q", K.eq(V("q"), 42))==[42]
def test_run_both(): assert K.run(0, "q", K.both(K.eq(V("q"), V("r")), K.eq(V("r"), 3)))==[3]
def test_solution_count_either(): assert K.solution_count(K.either(K.eq(V("q"), 1), K.eq(V("q"), 2)))==2
def test_run_limit(): assert K.run(1, "q", K.either(K.eq(V("q"), 1), K.eq(V("q"), 2)))==[1]
def test_ordered():
    K.unify(1, V("x")); assert K.last_call_ordered() is True
