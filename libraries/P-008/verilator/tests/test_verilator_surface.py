import verilatorfield as V

ADD = "module add(a, b, y); input [3:0] a; input [3:0] b; output [4:0] y; assign y = a + b; endmodule"
GATE = "module g(a, b, y); input a; input b; output y; assign y = a & ~b; endmodule"
MUX = "module mux(s, a, b, y); input s; input [7:0] a; input [7:0] b; output [7:0] y; assign y = s ? a : b; endmodule"

def test_parse_structure():
    m = V.parse_verilog(ADD)
    assert m["name"] == "add" and m["signals"]["a"]["width"] == 4 and m["signals"]["y"]["kind"] == "output"
def test_evaluate_add():
    m = V.parse_verilog(ADD)
    assert V.evaluate(m, {"a": 3, "b": 4}) == {"y": 7}
    assert V.evaluate(m, {"a": 15, "b": 1}) == {"y": 16}
def test_evaluate_masks_inputs():
    m = V.parse_verilog(ADD)
    assert V.evaluate(m, {"a": 31, "b": 0}) == {"y": 15}
def test_truth_table_gate():
    m = V.parse_verilog(GATE)
    assert V.truth_table(m) == [[(0, 0), (0,)], [(0, 1), (0,)], [(1, 0), (1,)], [(1, 1), (0,)]]
def test_mux():
    m = V.parse_verilog(MUX)
    assert V.evaluate(m, {"s": 1, "a": 10, "b": 20}) == {"y": 10}
    assert V.evaluate(m, {"s": 0, "a": 10, "b": 20}) == {"y": 20}
def test_concat():
    m = V.parse_verilog("module c(a, y); input [3:0] a; output [7:0] y; assign y = {a, a}; endmodule")
    assert V.evaluate(m, {"a": 5}) == {"y": 85}
def test_bit_and_part_select():
    m = V.parse_verilog("module s(a, hi, b2); input [7:0] a; output [3:0] hi; output b2; assign hi = a[7:4]; assign b2 = a[2]; endmodule")
    assert V.evaluate(m, {"a": 0b10110100}) == {"hi": 0b1011, "b2": 1}
def test_width_of():
    m = V.parse_verilog("module c(a, y); input [3:0] a; output [7:0] y; assign y = {a, a}; endmodule")
    assert V.width_of("{a, a}", m["signals"]) == 8
    assert V.width_of("a[2]", m["signals"]) == 1
    assert V.width_of("4'b1010", m["signals"]) == 4
    assert V.width_of("a | 8'hff", m["signals"]) == 8
def test_numbers():
    m = V.parse_verilog("module n(y); output [7:0] y; assign y = 8'hff; endmodule")
    assert V.evaluate(m, {}) == {"y": 255}
def test_shift_and_xor():
    m = V.parse_verilog("module sh(a, y, z); input [3:0] a; output [7:0] y; output [3:0] z; assign y = a << 2; assign z = a ^ 4'b0101; endmodule")
    assert V.evaluate(m, {"a": 3}) == {"y": 12, "z": 6}
def test_wire_chain():
    m = V.parse_verilog("module w(a, y); input [3:0] a; wire [3:0] t; output [3:0] y; assign t = a + 4'd1; assign y = t & 4'b1110; endmodule")
    assert V.evaluate(m, {"a": 5}) == {"y": 6}
def test_lint_width_mismatch():
    m = V.parse_verilog(ADD)
    assert V.lint(m) == ["width-mismatch: y expects 5 bits, expression gives 4"]
def test_lint_undriven_and_undeclared():
    m = V.parse_verilog("module u(a, y, z); input a; output y; output z; assign y = a | q; endmodule")
    w = V.lint(m)
    assert "undriven: z" in w and "undeclared: q" in w
def test_lint_multiple_driver():
    m = V.parse_verilog("module d(a, y); input a; output y; assign y = a; assign y = ~a; endmodule")
    assert V.lint(m) == ["multiple-driver: y"]
def test_lint_clean():
    m = V.parse_verilog(GATE)
    assert V.lint(m) == []
def test_module_stats():
    m = V.parse_verilog(ADD)
    assert V.module_stats(m) == {"inputs": 2, "outputs": 1, "wires": 0, "assigns": 1, "total_bits": 13}
def test_subtract():
    m = V.parse_verilog("module sub(a, b, y); input [3:0] a; input [3:0] b; output [3:0] y; assign y = a - b; endmodule")
    assert V.evaluate(m, {"a": 9, "b": 4}) == {"y": 5}
def test_call_stamps_ordered():
    V.evaluate(V.parse_verilog(GATE), {"a": 1, "b": 0})
    assert V.last_call_ordered() is True and len(V.last_call_stamps()) == 2
