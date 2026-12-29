import cpmpyfield as cp

def test_simple_solve():
    x = cp.intvar(0, 10, name="x"); y = cp.intvar(0, 10, name="y")
    m = cp.Model(x + y == 7, x > y)
    assert m.solve() is True
    assert x.value() + y.value() == 7 and x.value() > y.value()
def test_unsat():
    x = cp.intvar(0, 3, name="x")
    m = cp.Model(x > 5)
    assert m.solve() is False and x.value() is None
def test_alldifferent():
    xs = cp.intvar(1, 3, shape=3, name="x")
    m = cp.Model(cp.AllDifferent(xs))
    assert m.solve() is True
    assert sorted(v.value() for v in xs) == [1, 2, 3]
def test_allequal():
    xs = cp.intvar(0, 5, shape=3, name="x")
    m = cp.Model(cp.AllEqual(xs), xs[0] >= 2)
    assert m.solve() is True
    assert len({v.value() for v in xs}) == 1 and xs[0].value() >= 2
def test_maximize():
    x = cp.intvar(0, 10, name="x"); y = cp.intvar(0, 10, name="y")
    m = cp.Model(2 * x + 3 * y <= 14)
    m.maximize(3 * x + 4 * y)
    assert m.solve() is True and m.objective_value() == 21
def test_minimize():
    x = cp.intvar(0, 10, name="x")
    m = cp.Model(x >= 3)
    m.minimize(2 * x + 1)
    assert m.solve() is True and x.value() == 3 and m.objective_value() == 7
def test_solve_all_count():
    x = cp.intvar(0, 2, name="x"); y = cp.intvar(0, 2, name="y")
    m = cp.Model(x < y)
    assert m.solveAll() == 3
def test_boolvar():
    b = cp.boolvar(name="b"); x = cp.intvar(0, 10, name="x")
    m = cp.Model(b == 1, x == 4 * b + 1)
    assert m.solve() is True and b.value() == 1 and x.value() == 5
def test_count_expr():
    xs = cp.intvar(0, 2, shape=4, name="x")
    m = cp.Model(cp.Count(xs, 2) == 2, xs[0] == 2)
    assert m.solve() is True
    assert sum(1 for v in xs if v.value() == 2) == 2
def test_shape_2d():
    grid = cp.intvar(0, 1, shape=(2, 2), name="g")
    flat = [grid[i][j] for i in range(2) for j in range(2)]
    m = cp.Model(sum(flat) == 2, grid[0][0] == 1)
    assert m.solve() is True and sum(v.value() for v in flat) == 2
def test_arithmetic_expr():
    x = cp.intvar(0, 20, name="x")
    m = cp.Model(3 * (x - 2) == 12)
    assert m.solve() is True and x.value() == 6
def test_not_equal():
    x = cp.intvar(0, 2, name="x"); y = cp.intvar(0, 2, name="y")
    m = cp.Model(x != y, x == 1)
    assert m.solve() is True and y.value() != 1
def test_send_more_money_small():
    # scaled-down alphametic: AB + BA = CC over digits, A,B nonzero, all different
    A = cp.intvar(1, 9, name="A"); B = cp.intvar(1, 9, name="B"); C = cp.intvar(1, 9, name="C")
    m = cp.Model(cp.AllDifferent([A, B, C]), (10 * A + B) + (10 * B + A) == 10 * C + C)
    assert m.solve() is True
    assert A.value() + B.value() == C.value()
def test_stamps_ordered():
    x = cp.intvar(0, 1, name="x")
    cp.Model(x == 1).solve()
    assert cp.last_call_ordered() is True and len(cp.last_call_stamps()) == 2
