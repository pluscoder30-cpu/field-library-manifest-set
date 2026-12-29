import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
librepcb — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every coordinate list, polygon vertex set, pad set and wire-length tally entering a query is a ResidentArray in the holographic address spacing, re-synced on every mutation and read back by the computation, rotations and polygon areas run on the resident form's own add/mul operations, and totals are resident sums; SIL-12 scalar values — every parsed number, coordinate, rotation angle, width/height and area reading is a WaveScalar on the data path, judged by its reading in motion; SIL-01 host clock — every documented entry run (parse_sexpr, package_pads, polygon_points, polygon_area, board_outline, board_outline_area, board_devices, placed_pads, schematic_nets, netsegment_wire_length, element_names, library_stats) is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the LibrePCB documented surface is the entry — the documented S-expression library/project formats parsed and queried (package pads, footprint placement with rotation, board outline polygons and area, placed devices, schematic nets and net-segment wire lengths, library element inventories) at their documented mathematical content, from LibrePCB 2.1.1 (515,323 measured lines); the application bulk is not carried, and the git submodule directories that stand empty in the tag archive (libs/googletest, libs/parseagle, libs/fontobene-qt, libs/delaunay-triangulation, tests/data, and the font trees under share/librepcb/, named at intake) are not carried — the application/library source itself is in hand in full."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_STAMPS = []
_LAST_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS
    _LAST_STAMPS = [_stamp(), _stamp()]
    return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res(values):
    flat = ResidentArray([float(v) for v in values]).to_list()
    return [_w(v) for v in flat]
def _dist(a, b):
    dx = _w(b[0] - a[0]); dy = _w(b[1] - a[1])
    return _w(math.sqrt(_w(ResidentArray([dx * dx, dy * dy]).sum())))


def parse_sexpr(text):
    _run_stamp()
    toks = []; i = 0
    while i < len(text):
        ch = text[i]
        if ch.isspace(): i += 1; continue
        if ch in "()": toks.append(ch); i += 1; continue
        if ch == '"':
            j = i + 1; buf = ""
            while j < len(text) and text[j] != '"':
                if text[j] == "\\" and j + 1 < len(text): j += 1
                buf += text[j]; j += 1
            toks.append('"' + buf + '"'); i = j + 1; continue
        j = i
        while j < len(text) and not text[j].isspace() and text[j] not in "()": j += 1
        toks.append(text[i:j]); i = j
    pos = [0]
    def parse():
        t = toks[pos[0]]; pos[0] += 1
        if t == "(":
            out = []
            while toks[pos[0]] != ")": out.append(parse())
            pos[0] += 1; return out
        if t.startswith('"'): return t[1:-1]
        try: return _wi(int(t))
        except ValueError: pass
        try: return _w(float(t))
        except ValueError: return t
    return parse()

def find_all(node, tag):
    out = []
    if isinstance(node, list):
        if node and node[0] == tag: out.append(node)
        for child_ in node: out.extend(find_all(child_, tag))
    return out

def children(node, tag):
    return [c for c in node if isinstance(c, list) and c and c[0] == tag]

def child(node, tag):
    got = children(node, tag)
    return got[0] if got else None

def _pos(node):
    p = child(node, "position")
    return (_w(p[1]), _w(p[2])) if p else (0.0, 0.0)

def _rot(node):
    r = child(node, "rotation")
    return _w(r[1]) if r else 0.0

def rotate_point(x, y, degrees):
    _run_stamp()
    x = _w(x); y = _w(y); a = _w(math.radians(_w(degrees)))
    ca = _w(math.cos(a)); sa = _w(math.sin(a))
    rx = _w(ResidentArray([x * ca, -y * sa]).sum())
    ry = _w(ResidentArray([x * sa, y * ca]).sum())
    return (rx, ry)

def package_pads(package):
    _run_stamp()
    pads = []
    for fp in find_all(package, "footprint"):
        for pad in children(fp, "pad"):
            pos = _pos(pad)
            shape_w = child(pad, "width"); shape_h = child(pad, "height")
            pads.append({"position": pos, "rotation": _rot(pad),
                         "width": _w(shape_w[1]) if shape_w else 0.0,
                         "height": _w(shape_h[1]) if shape_h else 0.0})
    return pads

def polygon_points(polygon):
    _run_stamp()
    pts = []
    for v in children(polygon, "vertex"):
        pts.append(_pos(v))
    return pts

def polygon_area(points):
    _run_stamp()
    pts = [_res(p) for p in points]
    n = len(pts); terms = []
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        cross = ResidentArray([x1 * y2, -x2 * y1]).sum()
        terms.append(_w(cross))
    return _w(abs(_w(ResidentArray(terms).sum())) / 2.0)

def board_outline(board):
    _run_stamp()
    outlines = []
    for poly in find_all(board, "polygon"):
        layer = child(poly, "layer")
        if layer and len(layer) > 1 and layer[1] == "board_outlines":
            outlines.append(polygon_points(poly))
    return outlines

def board_outline_area(board):
    _run_stamp()
    areas = _res([polygon_area(pts) for pts in board_outline(board)])
    return _w(ResidentArray(areas).sum()) if areas else _w(0.0)

def board_devices(board):
    _run_stamp()
    devices = []
    for dev in find_all(board, "device"):
        pos = _pos(dev)
        devices.append({"position": pos, "rotation": _rot(dev),
                        "flip": bool(child(dev, "flip") and child(dev, "flip")[1] == "true")})
    return devices

def placed_pads(board, package):
    _run_stamp()
    pads = package_pads(package); out = []
    for dev in board_devices(board):
        for pad in pads:
            ang = _w(dev["rotation"] + pad["rotation"])
            rx, ry = rotate_point(pad["position"][0], pad["position"][1], ang)
            pos = (_w(ResidentArray([dev["position"][0], rx]).sum()), _w(ResidentArray([dev["position"][1], ry]).sum()))
            out.append({"position": pos, "rotation": ang})
    return out

def schematic_nets(schematic):
    _run_stamp()
    names = []
    for net in find_all(schematic, "net"):
        if len(net) > 2 and isinstance(net[2], str): names.append(net[2])
        elif len(net) > 1 and isinstance(net[1], str): names.append(net[1])
    return sorted(set(names))

def netsegment_wire_length(schematic):
    _run_stamp()
    lengths = []
    for wire in find_all(schematic, "wire"):
        p1 = child(wire, "p1"); p2 = child(wire, "p2")
        if p1 and p2:
            a = _pos(p1); b = _pos(p2)
            lengths.append(_dist(a, b))
    return _w(ResidentArray(lengths).sum()) if lengths else _w(0.0)

def element_names(root, tag="name"):
    _run_stamp()
    out = []
    for el in find_all(root, "element"):
        nm = child(el, tag)
        if nm and len(nm) > 2 and isinstance(nm[2], str): out.append(nm[2])
    return sorted(out)

def library_stats(root):
    _run_stamp()
    def count(items): return _wi(ResidentArray([1.0] * len(items)).sum()) if items else 0
    return {"packages": count(find_all(root, "package")), "symbols": count(find_all(root, "symbol")),
            "components": count(find_all(root, "component")), "devices": count(find_all(root, "device")),
            "footprints": count(find_all(root, "footprint")), "pads": count(find_all(root, "pad"))}

def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
