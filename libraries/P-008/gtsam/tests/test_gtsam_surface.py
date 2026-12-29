import math
import gtsamfield as G

def test_prior_residual_and_error():
    f = G.make_prior("x", [1.0, 2.0], 0.5)
    assert G.factor_residual(f, {"x": [1.0, 2.0]}) == [0.0, 0.0]
    assert G.factor_error(f, {"x": [2.0, 2.0]}) == 2.0
def test_between_residual():
    f = G.make_between("a", "b", [1.0], 1.0)
    assert G.factor_residual(f, {"a": [0.0], "b": [1.0]}) == [0.0]
    assert G.factor_residual(f, {"a": [0.0], "b": [3.0]}) == [2.0]
def test_range_residual_345():
    f = G.make_range("x", [3.0, 4.0], 5.0, 1.0)
    assert G.factor_residual(f, {"x": [0.0, 0.0]}) == [0.0]
    f2 = G.make_range("x", [3.0, 4.0], 4.0, 0.5)
    assert G.factor_residual(f2, {"x": [0.0, 0.0]}) == [2.0]
def test_graph_error_sums_factors():
    fs = [G.make_prior("x", [0.0], 1.0), G.make_prior("y", [0.0], 1.0)]
    assert G.graph_error(fs, {"x": [1.0], "y": [2.0]}) == 0.5 + 2.0
def test_gauss_newton_prior_only():
    out = G.gauss_newton([G.make_prior("x", [3.0, -1.0], 1.0)], {"x": [0.0, 0.0]})
    assert all(abs(a - b) < 1e-10 for a, b in zip(out["x"], [3.0, -1.0]))
def test_gauss_newton_chain_1d():
    fs = [G.make_prior("x1", [0.0], 1.0), G.make_between("x1", "x2", [1.0], 1.0), G.make_between("x2", "x3", [1.0], 1.0), G.make_prior("x3", [2.0], 1.0)]
    out = G.gauss_newton(fs, {"x1": [0.0], "x2": [0.0], "x3": [0.0]})
    assert abs(out["x1"][0] - 0.0) < 1e-9 and abs(out["x2"][0] - 1.0) < 1e-9 and abs(out["x3"][0] - 2.0) < 1e-9
    assert G.graph_error(fs, out) < 1e-18
def test_gauss_newton_range_localization():
    true = [2.0, 1.0]
    fs = [G.make_range("x", [0.0, 0.0], math.hypot(2.0, 1.0), 0.1),
          G.make_range("x", [4.0, 0.0], math.hypot(2.0, 1.0), 0.1),
          G.make_range("x", [1.0, 4.0], math.hypot(1.0, 3.0), 0.1),
          G.make_prior("x", [1.5, 0.5], 10.0)]
    out = G.gauss_newton(fs, {"x": [0.5, 0.2]})
    assert abs(out["x"][0] - 2.0) < 1e-3 and abs(out["x"][1] - 1.0) < 1e-3
def test_gauss_newton_reduces_error():
    fs = [G.make_prior("x", [1.0, 1.0], 1.0), G.make_range("x", [3.0, 4.0], 4.0, 0.5)]
    init = {"x": [0.0, 0.0]}
    out = G.gauss_newton(fs, init)
    assert G.graph_error(fs, out) < G.graph_error(fs, init)
def test_hessian_prior_is_information():
    H = G.hessian([G.make_prior("x", [0.0, 0.0], 0.5)], {"x": [1.0, 1.0]}, ["x"])
    assert H == [[4.0, 0.0], [0.0, 4.0]]
def test_hessian_between_structure():
    fs = [G.make_prior("a", [0.0], 1.0), G.make_between("a", "b", [1.0], 1.0)]
    H = G.hessian(fs, {"a": [0.0], "b": [1.0]}, ["a", "b"])
    assert H == [[2.0, -1.0], [-1.0, 1.0]]
def test_graph_stats():
    fs = [G.make_prior("x", [0.0], 1.0), G.make_between("x", "y", [1.0], 1.0), G.make_range("x", [0.0, 0.0], 1.0, 1.0)]
    s = G.graph_stats(fs)
    assert s == {"factors": 3, "by_type": {"prior": 1, "between": 1, "range": 1}}
def test_values_class_roundtrip():
    v = G.Values({"x": [1.0, 2.0]})
    v.add_delta("x", [0.5, -0.5])
    assert v.at("x") == [1.5, 1.5] and v.keys() == ["x"]
def test_call_stamps_ordered():
    G.gauss_newton([G.make_prior("x", [1.0], 1.0)], {"x": [0.0]})
    assert G.last_call_ordered() is True and len(G.last_call_stamps()) == 2
