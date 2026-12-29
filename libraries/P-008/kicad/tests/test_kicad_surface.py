import math
import kicadfield as K

BOARD = """(kicad_pcb (version 20240108) (generator pcbnew)
  (net 0 "")
  (net 1 "GND")
  (net 2 "VCC")
  (gr_line (start 0 0) (end 100 0) (layer "Edge.Cuts") (width 0.1))
  (gr_line (start 100 0) (end 100 80) (layer "Edge.Cuts") (width 0.1))
  (segment (start 10 10) (end 13 14) (width 0.25) (layer "F.Cu") (net 1))
  (segment (start 13 14) (end 13 24) (width 0.25) (layer "F.Cu") (net 1))
  (segment (start 20 20) (end 23 24) (width 0.5) (layer "F.Cu") (net 2))
  (via (at 30 30) (size 0.8) (drill 0.4) (layers "F.Cu" "B.Cu") (net 1))
  (footprint "Resistor_SMD:R_0603" (layer "F.Cu") (at 50 50)
    (pad "1" smd rect (at -0.8 0) (size 0.8 0.95) (layers "F.Cu") (net 1 "GND"))
    (pad "2" smd rect (at 0.8 0) (size 0.8 0.95) (layers "F.Cu") (net 2 "VCC")))
  (footprint "Capacitor_SMD:C_0603" (layer "F.Cu") (at 60 50)
    (pad "1" smd rect (at -0.8 0) (size 0.8 0.95) (layers "F.Cu") (net 1 "GND"))
    (pad "2" smd rect (at 0.8 0) (size 0.8 0.95) (layers "F.Cu") (net 2 "VCC"))))
"""

SCH = """(kicad_sch (version 20231120) (generator eeschema)
  (symbol (lib_id "Device:R") (at 50 50 0)
    (property "Reference" "R1" (at 52 48 0))
    (property "Value" "10k" (at 52 52 0)))
  (symbol (lib_id "Device:C") (at 80 50 0)
    (property "Reference" "C1" (at 82 48 0))
    (property "Value" "100n" (at 82 52 0)))
  (label "OUT" (at 100 50 0))
  (global_label "VCC" (at 50 30 0)))
"""

def board(): return K.parse_sexpr(BOARD)

def test_parse_sexpr_types():
    tree = K.parse_sexpr('(a 1 2.5 "x y" (b 3))')
    assert tree == ["a", 1, 2.5, "x y", ["b", 3]]
def test_board_nets():
    assert K.board_nets(board()) == ["", "GND", "VCC"]
def test_board_tracks():
    tracks = K.board_tracks(board())
    assert len(tracks) == 3 and tracks[0]["start"] == (10.0, 10.0) and tracks[0]["width"] == 0.25
def test_track_length_total_and_per_net():
    total, per_net = K.track_length(board())
    assert abs(total - (5.0 + 10.0 + 5.0)) < 1e-9
    assert abs(per_net[1] - 15.0) < 1e-9 and abs(per_net[2] - 5.0) < 1e-9
def test_board_vias():
    vias = K.board_vias(board())
    assert len(vias) == 1 and vias[0]["drill"] == 0.4 and vias[0]["size"] == 0.8
def test_board_pads():
    pads = K.board_pads(board())
    assert len(pads) == 4 and pads[0]["net"] == "GND" and pads[1]["net"] == "VCC"
def test_board_bbox():
    assert K.board_bbox(board()) == (0.0, 0.0, 100.0, 80.0)
def test_clearance_no_violation_at_small_minimum():
    # pads of the two footprints are >= 8.4mm apart centre-to-centre on different nets
    assert K.clearance_violations(board(), 0.1) == []
def test_clearance_violation_detected():
    b = K.parse_sexpr('(kicad_pcb (footprint "X" (at 0 0) (pad "1" smd rect (at 0 0) (size 1 1) (net 1 "A")) (pad "2" smd rect (at 1.2 0) (size 1 1) (net 2 "B"))))')
    v = K.clearance_violations(b, 0.5)
    assert len(v) == 1 and v[0][0] == "1" and v[0][1] == "2" and abs(v[0][2] - 0.2) < 1e-6
def test_clearance_same_net_ignored():
    b = K.parse_sexpr('(kicad_pcb (footprint "X" (at 0 0) (pad "1" smd rect (at 0 0) (size 1 1) (net 1 "A")) (pad "2" smd rect (at 1.2 0) (size 1 1) (net 1 "A"))))')
    assert K.clearance_violations(b, 0.5) == []
def test_schematic_symbols():
    assert K.schematic_symbols(K.parse_sexpr(SCH)) == ["C1", "R1"]
def test_schematic_labels():
    assert K.schematic_labels(K.parse_sexpr(SCH)) == ["OUT", "VCC"]
def test_board_stats():
    s = K.board_stats(board())
    assert s["nets"] == 3 and s["tracks"] == 3 and s["vias"] == 1 and s["pads"] == 4 and s["footprints"] == 2
    assert abs(s["track_length"] - 20.0) < 1e-9
def test_find_and_children():
    tree = board()
    assert len(K.find_all(tree, "segment")) == 3
    fps = K.find_all(tree, "footprint")
    assert len(K.children(fps[0], "pad")) == 2
def test_call_stamps_ordered():
    K.board_stats(board())
    assert K.last_call_ordered() is True and len(K.last_call_stamps()) == 2
