import math
import librepcbfield as L

PACKAGE = """(librepcb_package 11111111-1111-1111-1111-111111111111
  (name "en_US" "SOIC-8")
  (footprint 22222222-2222-2222-2222-222222222222
    (name "en_US" "SOIC-8")
    (pad 33333333-3333-3333-3333-333333333333 (position -1.27 -1.905) (rotation 0.0) (width 0.6) (height 1.5))
    (pad 44444444-4444-4444-4444-444444444444 (position 1.27 -1.905) (rotation 0.0) (width 0.6) (height 1.5))
    (pad 55555555-5555-5555-5555-555555555555 (position 1.27 1.905) (rotation 90.0) (width 0.6) (height 1.5))))
"""

BOARD = """(librepcb_board
  (polygon 66666666-6666-6666-6666-666666666666
    (layer board_outlines) (width 0.0) (fill false)
    (vertex (position 0.0 0.0) (angle 0.0))
    (vertex (position 50.0 0.0) (angle 0.0))
    (vertex (position 50.0 30.0) (angle 0.0))
    (vertex (position 0.0 30.0) (angle 0.0)))
  (device 77777777-7777-7777-7777-777777777777
    (position 10.0 10.0) (rotation 90.0) (flip false)))
"""

SCH = """(librepcb_schematic
  (netsegment 88888888-8888-8888-8888-888888888888
    (net 99999999-9999-9999-9999-999999999999 "GND")
    (wire (p1 (position 0.0 0.0)) (p2 (position 3.0 4.0)))
    (wire (p1 (position 3.0 4.0)) (p2 (position 3.0 10.0)))))
"""

LIB = """(librepcb_library
  (element aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa (name "en_US" "Resistors"))
  (element bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb (name "en_US" "Capacitors"))
  (package p1 (footprint f1 (pad x1 (position 0 0))))
  (symbol s1)
  (component c1))
"""

def approx(a, b, tol=1e-9): return abs(a - b) <= tol

def test_parse_sexpr():
    assert L.parse_sexpr('(a 1 2.5 "x" (b 3))') == ["a", 1, 2.5, "x", ["b", 3]]
def test_package_pads():
    pads = L.package_pads(L.parse_sexpr(PACKAGE))
    assert len(pads) == 3
    assert pads[0]["position"] == (-1.27, -1.905) and pads[0]["width"] == 0.6 and pads[2]["rotation"] == 90.0
def test_rotate_point_quarter_turn():
    x, y = L.rotate_point(1.0, 0.0, 90.0)
    assert approx(x, 0.0, 1e-12) and approx(y, 1.0, 1e-12)
def test_rotate_point_half_turn():
    x, y = L.rotate_point(2.0, 3.0, 180.0)
    assert approx(x, -2.0, 1e-12) and approx(y, -3.0, 1e-12)
def test_polygon_area_square():
    assert L.polygon_area([(0, 0), (4, 0), (4, 3), (0, 3)]) == 12.0
def test_polygon_area_triangle():
    assert L.polygon_area([(0, 0), (6, 0), (0, 4)]) == 12.0
def test_board_outline_area():
    assert L.board_outline_area(L.parse_sexpr(BOARD)) == 1500.0
def test_board_outline_points():
    outlines = L.board_outline(L.parse_sexpr(BOARD))
    assert len(outlines) == 1 and len(outlines[0]) == 4 and outlines[0][1] == (50.0, 0.0)
def test_board_devices():
    devs = L.board_devices(L.parse_sexpr(BOARD))
    assert len(devs) == 1 and devs[0]["position"] == (10.0, 10.0) and devs[0]["rotation"] == 90.0 and devs[0]["flip"] is False
def test_placed_pads_rotation():
    placed = L.placed_pads(L.parse_sexpr(BOARD), L.parse_sexpr(PACKAGE))
    assert len(placed) == 3
    # pad 1 at (-1.27, -1.905) rotated 90 deg -> (1.905, -1.27); device at (10,10)
    assert approx(placed[0]["position"][0], 11.905, 1e-9) and approx(placed[0]["position"][1], 8.73, 1e-9)
    assert placed[0]["rotation"] == 90.0
def test_schematic_nets():
    assert L.schematic_nets(L.parse_sexpr(SCH)) == ["GND"]
def test_netsegment_wire_length():
    assert L.netsegment_wire_length(L.parse_sexpr(SCH)) == 11.0
def test_element_names():
    assert L.element_names(L.parse_sexpr(LIB)) == ["Capacitors", "Resistors"]
def test_library_stats():
    s = L.library_stats(L.parse_sexpr(LIB))
    assert s == {"packages": 1, "symbols": 1, "components": 1, "devices": 0, "footprints": 1, "pads": 1}
def test_call_stamps_ordered():
    L.library_stats(L.parse_sexpr(LIB))
    assert L.last_call_ordered() is True and len(L.last_call_stamps()) == 2
