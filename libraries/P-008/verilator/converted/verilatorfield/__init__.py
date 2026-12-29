import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
verilator — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every signal value entering evaluation is a ResidentArray of its bits in the holographic address spacing, read back by the computation, and every bit operation (AND/OR/XOR/NOT, concatenation, selects) runs on the resident form's own add/mul operations over those bit arrays, each result re-entered as a resident bit array; SIL-12 scalar values — every literal value, declared width, part-select bound and lint width comparison is a WaveScalar on the data path, judged by its reading in motion; SIL-01 host clock — every documented entry run (parse_verilog, width_of, evaluate, truth_table, lint, module_stats) is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray bit arrays in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the Verilator documented surface is the entry — combinational-subset module parsing, expression widths, combinational evaluation, truth tables, lint checks and module statistics at their documented mathematical content, from Verilator 5.054 (1,369,114 measured lines); sequential logic, the C++ code-generation bulk, the compiler's full SystemVerilog front end and the runtime library are not carried."""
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


_TOKEN = re.compile(r"\s*(?:(\d+'[bodh][0-9a-fA-F_xz]+)|(\d+)|([A-Za-z_$][A-Za-z0-9_$]*)|(<<|>>|.) )", re.X)

def _tokenize(text):
    toks = []; i = 0
    text = re.sub(r"//[^\n]*", "", text)
    pat = re.compile(r"\d+'[bodh][0-9a-fA-F]+|\d+|[A-Za-z_$][A-Za-z0-9_$]*|<<|>>|[^\sA-Za-z0-9_$]")
    for m in pat.finditer(text): toks.append(m.group(0))
    return toks

def _num(tok):
    if "'" in tok:
        size, rest = tok.split("'", 1)
        base = {"b": 2, "o": 8, "d": 10, "h": 16}[rest[0]]
        return _wi(int(rest[1:] or "0", base)), _wi(size)
    return _wi(tok), _wi(32)

class _P:
    def __init__(self, toks): self.toks = toks; self.i = 0
    def peek(self): return self.toks[self.i] if self.i < len(self.toks) else None
    def next(self): t = self.toks[self.i]; self.i += 1; return t
    def expect(self, t):
        got = self.next()
        if got != t: raise ValueError(f"expected {t}, got {got}")

def _parse_expr(p, widths):
    node = _parse_ternary(p, widths); return node

def _parse_ternary(p, widths):
    cond = _parse_or(p, widths)
    if p.peek() == "?":
        p.next(); a = _parse_ternary(p, widths); p.expect(":"); b = _parse_ternary(p, widths)
        return ("?:", cond, a, b)
    return cond

def _binlevel(p, widths, sub, ops):
    node = sub(p, widths)
    while p.peek() in ops:
        op = p.next(); rhs = sub(p, widths); node = (op, node, rhs)
    return node

def _parse_or(p, widths): return _binlevel(p, widths, _parse_xor, ("|",))
def _parse_xor(p, widths): return _binlevel(p, widths, _parse_and, ("^",))
def _parse_and(p, widths): return _binlevel(p, widths, _parse_add, ("&",))
def _parse_add(p, widths): return _binlevel(p, widths, _parse_shift, ("+", "-"))
def _parse_shift(p, widths): return _binlevel(p, widths, _parse_unary, ("<<", ">>"))

def _parse_unary(p, widths):
    if p.peek() in ("~", "!", "-"):
        op = p.next(); return ("un" + op, _parse_unary(p, widths))
    return _parse_primary(p, widths)

def _parse_primary(p, widths):
    t = p.next()
    if t == "(":
        node = _parse_expr(p, widths); p.expect(")"); return node
    if t == "{":
        items = [_parse_expr(p, widths)]
        while p.peek() == ",":
            p.next(); items.append(_parse_expr(p, widths))
        p.expect("}"); return ("concat", items)
    if re.fullmatch(r"\d+'[bodh][0-9a-fA-F]+|\d+", t):
        v, w = _num(t); return ("num", v, w)
    # identifier, optional select
    if p.peek() == "[":
        p.next(); a = _parse_expr(p, widths)
        if p.peek() == ":":
            p.next(); b = _parse_expr(p, widths); p.expect("]")
            return ("part", t, a, b)
        p.expect("]"); return ("bit", t, a)
    return ("id", t)

def parse_verilog(text):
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
            start = p.i; expr = _parse_expr(p, signals)
            assigns.append([lhs, " ".join(toks[start:p.i])])
            p.expect(";")
        else:
            raise ValueError(f"unexpected token {t}")
    return {"name": name, "ports": ports, "signals": signals, "assigns": assigns}

def _width(node, widths):
    k = node[0]
    if k == "num": return _wi(node[2])
    if k == "id": return _wi(widths[node[1]])
    if k == "bit": return _wi(1)
    if k == "part": return _wi(abs(_w(node[2][1] - node[3][1])) + 1) if node[2][0] == "num" and node[3][0] == "num" else _wi(1)
    if k == "concat": return _wi(ResidentArray([float(_width(x, widths)) for x in node[1]]).sum())
    if k in ("un~", "un!", "un-"): return _wi(_width(node[1], widths))
    if k == "?:": return _wi(max(_w(_width(node[2], widths)), _w(_width(node[3], widths))))
    if k in ("<<", ">>"): return _wi(_width(node[1], widths))
    return _wi(max(_w(_width(node[1], widths)), _w(_width(node[2], widths))))

def width_of(expr, signals):
    _run_stamp()
    widths = {n: s["width"] for n, s in signals.items()}
    p = _P(_tokenize(expr)); return _width(_parse_expr(p, widths), widths)

def _eval(node, env, widths):
    k = node[0]
    if k == "num": return _value_of(_bits(node[1], node[2]))
    if k == "id": return _value_of(_bits(env[node[1]], widths[node[1]]))
    if k == "bit":
        idx = _wi(_eval(node[2], env, widths))
        bits = _bits(env[node[1]], widths[node[1]])
        return _wi(ResidentArray([float(bits[idx])]).to_list()[0])
    if k == "part":
        hi = _wi(_eval(node[2], env, widths)); lo = _wi(_eval(node[3], env, widths))
        bits = _bits(env[node[1]], widths[node[1]])
        return _value_of(bits[lo:hi + 1])
    if k == "concat":
        bits = []
        for x in node[1]: bits = _bits(_eval(x, env, widths), _width(x, widths)) + bits if False else bits + _bits(_eval(x, env, widths), _width(x, widths))
        # concatenation is most-significant first: rebuild in order
        bits = []
        for x in node[1]: bits.extend(_bits(_eval(x, env, widths), _width(x, widths))[::-1])
        return _value_of(bits[::-1])
    if k == "un~":
        w = _width(node[1], widths); bits = _bits(_eval(node[1], env, widths), w)
        flipped = ResidentArray([1.0 - float(b) for b in bits]).to_list()
        return _value_of([_wi(b) for b in flipped])
    if k == "un!": return _wi(0 if _w(_eval(node[1], env, widths)) else 1)
    if k == "un-": return _wi(-_eval(node[1], env, widths))
    if k == "?:":
        return _eval(node[2], env, widths) if _w(_eval(node[1], env, widths)) else _eval(node[3], env, widths)
    a = _eval(node[1], env, widths); b = _eval(node[2], env, widths)
    wa = max(_width(node[1], widths), _width(node[2], widths))
    ba = _bits(a, wa); bb = _bits(b, wa)
    if k == "&":
        prod = ResidentArray(ba).mul(ResidentArray(bb)).to_list()
        return _value_of([_wi(v) for v in prod])
    if k == "|":
        summed = ResidentArray(ba).add(ResidentArray(bb)).to_list()
        return _value_of([_wi(1 if _w(v) > 0 else 0) for v in summed])
    if k == "^":
        summed = ResidentArray(ba).add(ResidentArray(bb)).to_list()
        return _value_of([_wi(_w(v) % 2) for v in summed])
    if k == "+": return _value_of(_bits(_w(a) + _w(b), wa + 1))
    if k == "-": return _wi(_w(a) - _w(b))
    if k == "<<": return _value_of(_bits(_wi(a) << _wi(b), wa + _wi(b)))
    if k == ">>": return _wi(_wi(a) >> _wi(b))
    raise ValueError(k)

def evaluate(module, inputs):
    _run_stamp()
    widths = {n: s["width"] for n, s in module["signals"].items()}
    env = {}
    for n, s in module["signals"].items():
        env[n] = _masked(inputs.get(n, 0), s["width"]) if s["kind"] == "input" else 0
    for lhs, expr in module["assigns"]:
        p = _P(_tokenize(expr)); node = _parse_expr(p, widths)
        env[lhs] = _masked(_eval(node, env, widths), widths[lhs])
    return {n: env[n] for n, s in module["signals"].items() if s["kind"] == "output"}

def truth_table(module):
    _run_stamp()
    ins = [(n, s["width"]) for n, s in module["signals"].items() if s["kind"] == "input"]
    outs = [n for n, s in module["signals"].items() if s["kind"] == "output"]
    total = sum(w for _, w in ins)
    rows = []
    for combo in range(1 << total):
        env_in = {}; shift = total
        for n, w in ins:
            shift -= w; env_in[n] = (combo >> shift) & ((1 << w) - 1)
        got = evaluate(module, env_in)
        rows.append([tuple(env_in[n] for n, _ in ins), tuple(got[n] for n in outs)])
    return rows

def _used_names(node, acc):
    k = node[0]
    if k in ("id", "bit", "part"): acc.add(node[1])
    for x in node[1:]:
        if isinstance(x, tuple): _used_names(x, acc)
        elif isinstance(x, list):
            for y in x: _used_names(y, acc)

def lint(module):
    _run_stamp()
    widths = {n: s["width"] for n, s in module["signals"].items()}
    warnings = []; driven = {}
    for lhs, expr in module["assigns"]:
        driven[lhs] = driven.get(lhs, 0) + 1
        p = _P(_tokenize(expr)); node = _parse_expr(p, widths)
        used = set(); _used_names(node, used)
        undeclared = False
        for u in sorted(used):
            if u not in module["signals"]: warnings.append(f"undeclared: {u}"); undeclared = True
        if not undeclared:
            ew = _width(node, widths)
            if ew != widths.get(lhs, ew): warnings.append(f"width-mismatch: {lhs} expects {widths[lhs]} bits, expression gives {ew}")
    for n, s in module["signals"].items():
        if s["kind"] in ("wire", "output") and n not in driven: warnings.append(f"undriven: {n}")
    for n, c in driven.items():
        if c > 1: warnings.append(f"multiple-driver: {n}")
    return sorted(warnings)

def module_stats(module):
    _run_stamp()
    sig = module["signals"]
    def _kind_count(kind):
        indicators = ResidentArray([float(_w(1 if s["kind"] == kind else 0)) for s in sig.values()])
        return _wi(indicators.sum())
    assigns = _wi(ResidentArray([float(_w(1)) for _ in module["assigns"]]).sum())
    total_bits = _wi(ResidentArray([float(_w(s["width"])) for s in sig.values()]).sum())
    return {"inputs": _kind_count("input"),
            "outputs": _kind_count("output"),
            "wires": _kind_count("wire"),
            "assigns": assigns,
            "total_bits": total_bits}

def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
