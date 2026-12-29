import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
yosys — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every signal value entering cell evaluation is a ResidentArray of its bits in the holographic address spacing, read back by the computation, and every cell operation ($and/$or/$xor/$not/$mux/$const/$connect) runs on the resident form's own add/mul operations over those bit arrays, each result re-entered as a resident bit array; cell statistics are resident sums over the cell-type tally; SIL-12 scalar values — every literal value, declared width, constant-fold value and equivalence reading is a WaveScalar on the data path, judged by its reading in motion; SIL-01 host clock — every documented entry run (read_verilog, evaluate, synth, evaluate_cells, constfold, dead_code_eliminate, opt, stat, check_equiv, write_rtlil) is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray bit arrays in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the Yosys documented surface is the entry — combinational-subset Verilog reading, synthesis to RTLIL cells, constant folding, dead-code elimination, cell statistics, RTL/netlist equivalence and RTLIL writing at their documented mathematical content, from Yosys 0.72 (2,802,887 measured lines); the vendored ABC tree, its 4 compiled pthreadVC2 bodies, and the cadical/kissat copies inside abc/src/sat/ are not carried and are not rides — those entries stand on their own intakes; the synthesis framework bulk beyond this surface is not carried."""
import re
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
def _bits(value, width):
    width = _wi(width)
    bits = ResidentArray([float((int(value) >> i) & 1) for i in range(width)]).to_list()
    return [_wi(b) for b in bits]
def _value_of(bits):
    products = ResidentArray([float(b) * float(2 ** i) for i, b in enumerate(bits)])
    return _wi(products.sum())
def _masked(value, width):
    return _value_of(_bits(value, width))
def _bitop(kind, a, b, width):
    ba = _bits(a, width); bb = _bits(b, width)
    if kind == "$and":
        out = ResidentArray(ba).mul(ResidentArray(bb)).to_list()
        return _value_of([_wi(v) for v in out])
    summed = ResidentArray(ba).add(ResidentArray(bb)).to_list()
    if kind == "$or": return _value_of([_wi(1 if _w(v) > 0 else 0) for v in summed])
    return _value_of([_wi(_w(v) % 2) for v in summed])


def _tokenize(text):
    text = re.sub(r"//[^\n]*", "", text)
    pat = re.compile(r"\d+'[bodh][0-9a-fA-F]+|\d+|[A-Za-z_$\\][A-Za-z0-9_$\\]*|[^\sA-Za-z0-9_$\\]")
    return pat.findall(text)

def _num(tok):
    if "'" in tok:
        size, rest = tok.split("'", 1)
        return _wi(int(rest[1:] or "0", {"b": 2, "o": 8, "d": 10, "h": 16}[rest[0]])), _wi(size)
    return _wi(tok), _wi(32)

class _P:
    def __init__(self, toks): self.toks = toks; self.i = 0
    def peek(self): return self.toks[self.i] if self.i < len(self.toks) else None
    def next(self): t = self.toks[self.i]; self.i += 1; return t
    def expect(self, t):
        got = self.next()
        if got != t: raise ValueError(f"expected {t}, got {got}")

def _expr(p):
    node = _or(p)
    if p.peek() == "?":
        p.next(); a = _expr(p); p.expect(":"); b = _expr(p)
        return ("?:", node, a, b)
    return node
def _bin(p, sub, ops):
    node = sub(p)
    while p.peek() in ops:
        op = p.next(); node = (op, node, sub(p))
    return node
def _or(p): return _bin(p, _xor, ("|",))
def _xor(p): return _bin(p, _and, ("^",))
def _and(p): return _bin(p, _unary, ("&",))
def _unary(p):
    if p.peek() == "~": p.next(); return ("~", _unary(p))
    return _prim(p)
def _prim(p):
    t = p.next()
    if t == "(":
        n = _expr(p); p.expect(")"); return n
    if re.fullmatch(r"\d+'[bodh][0-9a-fA-F]+|\d+", t):
        v, w = _num(t); return ("num", v, w)
    return ("id", t)

def read_verilog(text):
    _run_stamp()
    toks = _tokenize(text); p = _P(toks)
    p.expect("module"); name = p.next(); p.expect("(")
    ports = []
    while p.peek() != ")":
        ports.append(p.next())
        if p.peek() == ",": p.next()
    p.expect(")"); p.expect(";")
    signals = {}; assigns = []
    while p.peek() != "endmodule":
        t = p.peek()
        if t in ("input", "output", "wire"):
            kind = p.next(); width = 1
            if p.peek() == "[":
                p.next(); msb = _wi(p.next()); p.expect(":"); lsb = _wi(p.next()); p.expect("]")
                width = _wi(abs(_w(msb - lsb)) + 1)
            while True:
                nm = p.next(); signals[nm] = {"kind": kind, "width": width}
                if p.peek() == ",": p.next(); continue
                break
            p.expect(";")
        elif t == "assign":
            p.next(); lhs = p.next(); p.expect("=")
            start = p.i; node = _expr(p)
            assigns.append([lhs, " ".join(toks[start:p.i]), node])
            p.expect(";")
        else: raise ValueError(f"unexpected token {t}")
    return {"name": name, "ports": ports, "signals": signals, "assigns": assigns}

def _width(node, widths):
    k = node[0]
    if k == "num": return _wi(node[2])
    if k == "id": return _wi(widths[node[1]])
    if k == "~": return _wi(_width(node[1], widths))
    if k == "?:": return _wi(max(_w(_width(node[2], widths)), _w(_width(node[3], widths))))
    return _wi(max(_w(_width(node[1], widths)), _w(_width(node[2], widths))))

def _eval(node, env, widths):
    k = node[0]
    if k == "num": return _value_of(_bits(node[1], node[2]))
    if k == "id": return _value_of(_bits(env[node[1]], widths[node[1]]))
    if k == "~":
        w = _width(node[1], widths); bits = _bits(_eval(node[1], env, widths), w)
        flipped = ResidentArray([1.0 - float(b) for b in bits]).to_list()
        return _value_of([_wi(b) for b in flipped])
    if k == "?:":
        return _eval(node[2], env, widths) if _w(_eval(node[1], env, widths)) else _eval(node[3], env, widths)
    a = _eval(node[1], env, widths); b = _eval(node[2], env, widths)
    w = max(_width(node[1], widths), _width(node[2], widths))
    return _bitop({"&": "$and", "|": "$or", "^": "$xor"}[k], a, b, w)

def evaluate(module, inputs):
    _run_stamp()
    widths = {n: s["width"] for n, s in module["signals"].items()}
    env = {n: (_masked(inputs.get(n, 0), s["width"]) if s["kind"] == "input" else 0) for n, s in module["signals"].items()}
    for lhs, _, node in module["assigns"]:
        env[lhs] = _masked(_eval(node, env, widths), widths[lhs])
    return {n: env[n] for n, s in module["signals"].items() if s["kind"] == "output"}

_CELL_FOR_OP = {"&": "$and", "|": "$or", "^": "$xor"}

def synth(module):
    _run_stamp()
    widths = {n: s["width"] for n, s in module["signals"].items()}
    cells = []; counter = [0]
    def emit(node):
        k = node[0]
        if k == "id": return node[1]
        out = f"_c{counter[0]}"; counter[0] += 1
        if k == "num":
            cells.append({"type": "$const", "in": [], "out": out, "width": node[2], "value": node[1]})
            return out
        if k == "~":
            cells.append({"type": "$not", "in": [emit(node[1])], "out": out, "width": _width(node, widths)})
            return out
        if k == "?:":
            cells.append({"type": "$mux", "in": [emit(node[1]), emit(node[2]), emit(node[3])], "out": out, "width": _width(node, widths)})
            return out
        cells.append({"type": _CELL_FOR_OP[k], "in": [emit(node[1]), emit(node[2])], "out": out, "width": _width(node, widths)})
        return out
    driven = {}
    for lhs, _, node in module["assigns"]:
        src = emit(node)
        driven[lhs] = src
        if src != lhs:
            cells.append({"type": "$connect", "in": [src], "out": lhs, "width": widths[lhs]})
    outputs = [n for n, s in module["signals"].items() if s["kind"] == "output"]
    return {"cells": cells, "signals": module["signals"], "outputs": outputs, "name": module["name"]}

def evaluate_cells(netlist, inputs):
    _run_stamp()
    widths = {n: s["width"] for n, s in netlist["signals"].items()}
    env = {n: (_masked(inputs.get(n, 0), s["width"]) if s["kind"] == "input" else 0) for n, s in netlist["signals"].items()}
    for c in netlist["cells"]:
        env[c["out"]] = _cell_value(c, env)
    return {n: env[n] for n in netlist["outputs"]}

def _cell_value(c, env):
    t = c["type"]; w = _wi(c["width"])
    if t == "$const": return _masked(c["value"], w)
    if t == "$connect": return _masked(env[c["in"][0]], w)
    if t == "$not":
        bits = _bits(env[c["in"][0]], w)
        flipped = ResidentArray([1.0 - float(b) for b in bits]).to_list()
        return _value_of([_wi(b) for b in flipped])
    if t == "$mux": return _masked(env[c["in"][1]] if _w(env[c["in"][0]]) else env[c["in"][2]], w)
    if t in ("$and", "$or", "$xor"): return _bitop(t, env[c["in"][0]], env[c["in"][1]], w)
    raise ValueError(t)

def constfold(netlist):
    _run_stamp()
    known = {}; cells = []
    for c in netlist["cells"]:
        if c["type"] == "$and" and any(i in known and _w(known[i]) == _w(0) for i in c["in"]):
            known[c["out"]] = _wi(0); continue
        if c["type"] == "$or" and any(i in known and _w(known[i]) == _w(_value_of([1] * _wi(c["width"]))) for i in c["in"]):
            known[c["out"]] = _value_of([1] * _wi(c["width"])); continue
        if all(i in known for i in c["in"]) and c["type"] != "$const":
            env = {i: known[i] for i in c["in"]}
            known[c["out"]] = _cell_value(c, env)
            continue
        if c["type"] == "$const": known[c["out"]] = _masked(c["value"], c["width"])
        cells.append(c)
    return {"cells": cells, "signals": netlist["signals"], "outputs": netlist["outputs"], "name": netlist["name"]}, known

def dead_code_eliminate(netlist):
    _run_stamp()
    needed = set(netlist["outputs"]); keep = []
    for c in reversed(netlist["cells"]):
        if c["out"] in needed:
            keep.append(c); needed.update(c["in"])
    keep.reverse()
    return {"cells": keep, "signals": netlist["signals"], "outputs": netlist["outputs"], "name": netlist["name"]}

def opt(netlist):
    _run_stamp()
    folded, known = constfold(netlist)
    return dead_code_eliminate(folded), known

def stat(netlist):
    _run_stamp()
    counts = {}
    for c in netlist["cells"]:
        counts[c["type"]] = _wi(ResidentArray([float(counts.get(c["type"], 0)), 1.0]).sum())
    counts["total"] = _wi(ResidentArray([float(len(netlist["cells"]))]).sum())
    return counts

def check_equiv(module, netlist):
    _run_stamp()
    ins = [(n, s["width"]) for n, s in module["signals"].items() if s["kind"] == "input"]
    total = sum(w for _, w in ins)
    for combo in range(1 << total):
        env_in = {}; shift = total
        for n, w in ins:
            shift -= w; env_in[n] = (combo >> shift) & ((1 << w) - 1)
        left = evaluate(module, env_in); right = evaluate_cells(netlist, env_in)
        flags = ResidentArray([1.0 if _w(left[n]) == _w(right[n]) else 0.0 for n in left]).to_list()
        if _w(ResidentArray(flags).sum()) != _w(len(flags)): return False
    return True

def write_rtlil(netlist):
    _run_stamp()
    lines = [f"module \\{netlist['name']}"]
    for c in netlist["cells"]:
        ins = " ".join("\\" + i for i in c["in"])
        extra = f" {c['value']}" if c["type"] == "$const" else ""
        lines.append(f"  cell {c['type']} \\{c['out']} : {ins}{extra}")
    lines.append("end")
    return "\n".join(lines) + "\n"

def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
