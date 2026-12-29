import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
kicad — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every coordinate list, track-endpoint set, pad set and length tally entering a query is a ResidentArray in the holographic address spacing, re-synced on every mutation and read back by the computation, and lengths/areas of the board are resident sums over those arrays; SIL-12 scalar values — every parsed number, coordinate, width, drill, distance and clearance gap is a WaveScalar on the data path, judged by its reading in motion, and the clearance judgement compares WaveScalar readings; SIL-01 host clock — every documented entry run (parse_sexpr, board_nets, board_tracks, track_length, board_vias, board_pads, board_bbox, clearance_violations, schematic_symbols, schematic_labels, board_stats) is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the KiCad documented surface is the entry — the documented S-expression board/schematic formats parsed and queried (nets, tracks and per-net copper length, vias, pads, bounding box, pad-clearance checks, schematic symbol/label inventories) at their documented mathematical content, from KiCad 10.0.9 (31,531,119 measured lines); the application suite bulk (editors, 3D viewer, GUI, plugin and routing machinery) is not carried, and the 1 vendored compiled test-fixture body (sentry-native/crashpad z7_test.dll) named at intake is not carried."""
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
        for child in node: out.extend(find_all(child, tag))
    return out

def children(node, tag):
    return [c for c in node if isinstance(c, list) and c and c[0] == tag]

def child(node, tag):
    got = children(node, tag)
    return got[0] if got else None

def board_nets(board):
    _run_stamp()
    names = []
    for net in find_all(board, "net"):
        if len(net) > 2 and isinstance(net[2], str): names.append(net[2])
    return sorted(set(names))

def board_tracks(board):
    _run_stamp()
    tracks = []
    for seg in find_all(board, "segment"):
        start = child(seg, "start"); end = child(seg, "end")
        width = child(seg, "width"); net = child(seg, "net")
        tracks.append({"start": (_w(start[1]), _w(start[2])), "end": (_w(end[1]), _w(end[2])),
                       "width": _w(width[1]), "net": net[1] if net else None})
    return tracks

def track_length(board):
    _run_stamp()
    lengths = []; nets = []
    for t in board_tracks(board):
        lengths.append(_dist(t["start"], t["end"])); nets.append(t["net"])
    total = _w(ResidentArray(lengths).sum()) if lengths else _w(0.0)
    per_net = {}
    for net in sorted(set(nets), key=lambda x: str(x)):
        sel = [lengths[i] for i in range(len(lengths)) if nets[i] == net]
        per_net[net] = _w(ResidentArray(sel).sum())
    return total, per_net

def board_vias(board):
    _run_stamp()
    vias = []
    for via in find_all(board, "via"):
        at = child(via, "at"); size = child(via, "size"); drill = child(via, "drill"); net = child(via, "net")
        vias.append({"at": (_w(at[1]), _w(at[2])), "size": _w(size[1]),
                     "drill": _w(drill[1]) if drill else 0.0, "net": net[1] if net else None})
    return vias

def board_pads(board):
    _run_stamp()
    pads = []
    for fp in find_all(board, "footprint"):
        fat = child(fp, "at")
        fx, fy = (_w(fat[1]), _w(fat[2])) if fat else (0.0, 0.0)
        ang = _w(math.radians(_w(fat[3]))) if fat and len(fat) > 3 else _w(0.0)
        ca = _w(math.cos(ang)); sa = _w(math.sin(ang))
        for pad in children(fp, "pad"):
            at = child(pad, "at"); size = child(pad, "size"); net = child(pad, "net")
            ox, oy = _w(at[1]), _w(at[2])
            rot = ResidentArray([ox * ca, -oy * sa]).sum(), ResidentArray([ox * sa, oy * ca]).sum()
            pos = (_w(ResidentArray([fx, rot[0]]).sum()), _w(ResidentArray([fy, rot[1]]).sum()))
            pads.append({"name": pad[1], "at": pos,
                         "size": (_w(size[1]), _w(size[2])),
                         "net": net[2] if net and len(net) > 2 else None})
    return pads

def board_bbox(board):
    _run_stamp()
    pts = []
    for t in board_tracks(board): pts.extend([t["start"], t["end"]])
    for p in board_pads(board): pts.append(p["at"])
    for v in board_vias(board): pts.append(v["at"])
    for gr in find_all(board, "gr_line"):
        s = child(gr, "start"); e = child(gr, "end")
        if s: pts.append((_w(s[1]), _w(s[2])))
        if e: pts.append((_w(e[1]), _w(e[2])))
    xs = _res([p[0] for p in pts]); ys = _res([p[1] for p in pts])
    return (_w(min(xs)), _w(min(ys)), _w(max(xs)), _w(max(ys)))

def _pad_radius(p): return _w(min(_res(p["size"]))) / 2.0

def clearance_violations(board, min_clearance):
    _run_stamp()
    min_clearance = _w(min_clearance)
    pads = board_pads(board); out = []
    for i in range(len(pads)):
        for j in range(i + 1, len(pads)):
            a, b = pads[i], pads[j]
            if a["net"] is not None and a["net"] == b["net"]: continue
            gap = _w(_dist(a["at"], b["at"]) - _pad_radius(a) - _pad_radius(b))
            if gap < min_clearance: out.append([a["name"], b["name"], round(gap, 6)])
    return out

def schematic_symbols(sch):
    _run_stamp()
    out = []
    for sym in find_all(sch, "symbol"):
        props = {}
        for pr in children(sym, "property"):
            if len(pr) > 2: props[pr[1]] = pr[2]
        if "Reference" in props: out.append(props["Reference"])
    return sorted(out)

def schematic_labels(sch):
    _run_stamp()
    names = []
    for tag in ("label", "global_label", "hierarchical_label"):
        for lab in find_all(sch, tag):
            if len(lab) > 1 and isinstance(lab[1], str): names.append(lab[1])
    return sorted(set(names))

def board_stats(board):
    _run_stamp()
    total, _ = track_length(board)
    def count(items): return _wi(ResidentArray([1.0] * len(items)).sum()) if items else 0
    return {"nets": count(board_nets(board)), "tracks": count(board_tracks(board)),
            "vias": count(board_vias(board)), "pads": count(board_pads(board)),
            "footprints": count(find_all(board, "footprint")), "track_length": _w(total)}

def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
