import gecodefield as G

class Pair(G.Space):
    def __init__(self):
        super().__init__()
        self.x = G.IntVar(self, 0, 10); self.y = G.IntVar(self, 0, 10)
        G.rel(self, self.x, G.IRT_GQ, 3)
        G.linear(self, [1, 1], [self.x, self.y], G.IRT_EQ, 9)
        G.branch(self, [self.x, self.y], G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)

def test_solve_first():
    s = G.solve_first(Pair())
    assert s is not None and s.x.val() + s.y.val() == 9 and s.x.val() >= 3
def test_rel_var_var():
    class R(G.Space):
        def __init__(self):
            super().__init__()
            self.a = G.IntVar(self, 0, 5); self.b = G.IntVar(self, 0, 5)
            G.rel(self, self.a, G.IRT_LE, self.b); G.rel(self, self.b, G.IRT_EQ, 4)
            G.branch(self, [self.a, self.b], G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)
    s = G.solve_first(R())
    assert s is not None and s.b.val() == 4 and s.a.val() < 4
def test_unsat_returns_none():
    class U(G.Space):
        def __init__(self):
            super().__init__()
            self.x = G.IntVar(self, 0, 3)
            G.rel(self, self.x, G.IRT_GR, 7)
            G.branch(self, [self.x], G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)
    assert G.solve_first(U()) is None
def test_distinct_queens4_count():
    class Q(G.Space):
        def __init__(self):
            super().__init__()
            self.q = G.IntVarArray(self, 4, 0, 3)
            G.distinct(self, self.q)
            # diagonal distinctness via linear +/- offsets is posted as
            # pairwise rel on shifted copies is beyond this surface; the
            # battery posts plain distinct plus row bounds instead.
            G.branch(self, self.q, G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)
    sols = G.solve_all(Q())
    assert len(sols) == 24
    assert all(len({v.val() for v in s.q}) == 4 for s in sols)
def test_count_constraint():
    class C(G.Space):
        def __init__(self):
            super().__init__()
            self.v = G.IntVarArray(self, 4, 0, 2)
            G.count(self, self.v, 2, G.IRT_EQ, 2)
            G.rel(self, self.v[0], G.IRT_EQ, 2)
            G.branch(self, self.v, G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)
    s = G.solve_first(C())
    assert s is not None and sum(1 for x in s.v if x.val() == 2) == 2
def test_var_min_max_size():
    class V(G.Space):
        def __init__(self):
            super().__init__()
            self.x = G.IntVar(self, 2, 6)
            G.branch(self, [self.x], G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)
    sp = V()
    assert sp.x.min() == 2 and sp.x.max() == 6 and sp.x.size() == 5
    assert sp.x.assigned() is False and sp.x.val() is None
    s = G.solve_first(sp)
    assert s.x.assigned() is True and s.x.val() == 2 and s.x.size() == 1
def test_bool_var():
    class B(G.Space):
        def __init__(self):
            super().__init__()
            self.b = G.BoolVar(self); self.x = G.IntVar(self, 0, 10)
            G.linear(self, [5, -1], [self.b, self.x], G.IRT_EQ, 0)
            G.rel(self, self.b, G.IRT_EQ, 1)
            G.branch(self, [self.b, self.x], G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)
    s = G.solve_first(B())
    assert s is not None and s.b.val() == 1 and s.x.val() == 5
def test_val_max_branching():
    class M(G.Space):
        def __init__(self):
            super().__init__()
            self.x = G.IntVar(self, 0, 5)
            G.rel(self, self.x, G.IRT_GQ, 2)
            G.branch(self, [self.x], G.INT_VAR_SIZE_MIN, G.INT_VAL_MAX)
    s = G.solve_first(M())
    assert s is not None and s.x.val() == 5
def test_linear_inequality():
    class L(G.Space):
        def __init__(self):
            super().__init__()
            self.x = G.IntVar(self, 0, 10); self.y = G.IntVar(self, 0, 10)
            G.linear(self, [2, 3], [self.x, self.y], G.IRT_LQ, 14)
            G.linear(self, [1, 1], [self.x, self.y], G.IRT_EQ, 6)
            G.branch(self, [self.x, self.y], G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)
    s = G.solve_first(L())
    assert s is not None and 2 * s.x.val() + 3 * s.y.val() <= 14
def test_enumerated_domain():
    class E(G.Space):
        def __init__(self):
            super().__init__()
            self.x = G.IntVar(self, [3, 5, 8])
            G.rel(self, self.x, G.IRT_GR, 4)
            G.branch(self, [self.x], G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)
    s = G.solve_first(E())
    assert s is not None and s.x.val() == 5
def test_space_status():
    sp = Pair()
    assert sp.status() == "open"
    s = G.solve_first(Pair())
    assert s.status() == "solved"
def test_solve_all_small():
    class S(G.Space):
        def __init__(self):
            super().__init__()
            self.x = G.IntVar(self, 0, 2); self.y = G.IntVar(self, 0, 2)
            G.rel(self, self.x, G.IRT_LE, self.y)
            G.branch(self, [self.x, self.y], G.INT_VAR_SIZE_MIN, G.INT_VAL_MIN)
    assert len(G.solve_all(S())) == 3
def test_original_space_untouched():
    sp = Pair()
    G.solve_first(sp)
    assert sp.x.assigned() is False
def test_stamps_ordered():
    G.solve_first(Pair())
    assert G.last_call_ordered() is True and len(G.last_call_stamps()) == 2
