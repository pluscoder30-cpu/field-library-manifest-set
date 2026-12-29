import yosysfield as Y

G = "module g(a, b, y); input a; input b; output y; assign y = a & ~b; endmodule"
W = "module w(a, b, y); input [3:0] a; input [3:0] b; output [3:0] y; assign y = a | b; endmodule"
DEAD = "module d(a, y, z); input a; output y; output z; assign y = a; assign z = a & a; endmodule"

def test_read_verilog():
    m = Y.read_verilog(G)
    assert m["name"] == "g" and m["signals"]["a"]["width"] == 1 and len(m["assigns"]) == 1
def test_evaluate_rtl():
    m = Y.read_verilog(G)
    assert Y.evaluate(m, {"a": 1, "b": 0}) == {"y": 1}
    assert Y.evaluate(m, {"a": 1, "b": 1}) == {"y": 0}
def test_synth_stat():
    n = Y.synth(Y.read_verilog(G))
    s = Y.stat(n)
    assert s["$not"] == 1 and s["$and"] == 1 and s["$connect"] == 1 and s["total"] == 3
def test_synth_wide_stat():
    n = Y.synth(Y.read_verilog(W))
    assert Y.stat(n)["$or"] == 1
    assert Y.evaluate_cells(n, {"a": 0b1010, "b": 0b0101}) == {"y": 0b1111}
def test_evaluate_cells_matches_rtl():
    m = Y.read_verilog(G); n = Y.synth(m)
    for a in (0, 1):
        for b in (0, 1):
            assert Y.evaluate_cells(n, {"a": a, "b": b}) == Y.evaluate(m, {"a": a, "b": b})
def test_check_equiv():
    m = Y.read_verilog(G)
    assert Y.check_equiv(m, Y.synth(m)) is True
def test_check_equiv_detects_difference():
    m = Y.read_verilog(G)
    other = Y.read_verilog("module h(a, b, y); input a; input b; output y; assign y = a | b; endmodule")
    assert Y.check_equiv(m, Y.synth(other)) is False
def test_mux_synth():
    m = Y.read_verilog("module mx(s, a, b, y); input s; input a; input b; output y; assign y = s ? a : b; endmodule")
    n = Y.synth(m)
    assert Y.stat(n)["$mux"] == 1
    assert Y.evaluate_cells(n, {"s": 0, "a": 1, "b": 0}) == {"y": 0}
    assert Y.check_equiv(m, n) is True
def test_constfold():
    m = Y.read_verilog("module cf(a, y); input a; output y; assign y = a & 1'b0; endmodule")
    n = Y.synth(m)
    folded, known = Y.constfold(n)
    assert known.get("y", known.get("_c0")) == 0 or 0 in known.values()
    assert Y.stat(folded)["total"] < Y.stat(n)["total"]
def test_dead_code_eliminate():
    m = Y.read_verilog(DEAD); n = Y.synth(m)
    trimmed = Y.dead_code_eliminate({"cells": n["cells"], "signals": n["signals"], "outputs": ["y"], "name": n["name"]})
    assert Y.stat(trimmed)["total"] < Y.stat(n)["total"]
    assert all(c["out"] != "z" for c in trimmed["cells"])
def test_opt_keeps_equiv_on_live_design():
    m = Y.read_verilog(G); n = Y.synth(m)
    opted, known = Y.opt(n)
    assert Y.check_equiv(m, opted) is True
def test_write_rtlil():
    n = Y.synth(Y.read_verilog(G))
    text = Y.write_rtlil(n)
    assert text.startswith("module \\g\n") and "cell $and" in text and text.endswith("end\n")
def test_xor_chain():
    m = Y.read_verilog("module x(a, b, y); input a; input b; output y; assign y = a ^ b ^ 1'b1; endmodule")
    n = Y.synth(m)
    assert Y.evaluate_cells(n, {"a": 1, "b": 1}) == {"y": 1}
    assert Y.check_equiv(m, n) is True
def test_constant_output():
    m = Y.read_verilog("module k(y); output [3:0] y; assign y = 4'd9; endmodule")
    n = Y.synth(m)
    assert Y.evaluate_cells(n, {}) == {"y": 9}
def test_call_stamps_ordered():
    Y.synth(Y.read_verilog(G))
    assert Y.last_call_ordered() is True and len(Y.last_call_stamps()) == 2
