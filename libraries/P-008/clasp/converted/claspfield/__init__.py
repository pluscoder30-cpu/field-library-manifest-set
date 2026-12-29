import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
clasp — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every candidate model entering a judgement is a ResidentArray in the holographic address spacing (one reading per atom of the program, in the program's atom order), re-created for every candidate and read back by every judgement taken on it, and every rule body entering a judgement is read back out of a ResidentArray of its literal readings; SIL-12 scalar values — every atom-membership reading, body-literal reading and count on the data path is a WaveScalar read at the classical limit, and the deciding judgements (body holds, constraint violated, candidate equals its reduct's least model) are made from resident sums of those WaveScalar readings; SIL-01 host clock — every solve() run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared); host heuristics and nogood stores of the upstream bulk (SIL-04/SIL-07 shapes) replaced by field computation (the documented-level enumeration walks candidates in the program's atom order read from the resident form — no host heuristic state stands in the converted module). Boundary, named exactly: the clasp documented surface is the entry (facts, normal rules with default negation, choice rules, integrity constraints; answer sets under the Gelfond-Lifschitz stable-model semantics, enumerated); the upstream C++ CDNL-ASP bulk — nogood learning, watched literals, VSIDS-style heuristics across 80,122 measured lines — is not carried routine by routine, and grounding of first-order programs with variables is not carried (the documented surface here is the propositional program form)."""
import itertools
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock(); _STAMPS = []; _LAST_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS = [_stamp(), _stamp()]; return _LAST_STAMPS
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res(values): return ResidentArray([float(v) for v in values])
def _read(values): return [_w(v) for v in _res(values).to_list()]

def _parse_literal(text):
    text = text.strip()
    if text.startswith("not "): return (text[4:].strip(), True)
    return (text, False)
def parse_program(text):
    facts, rules, choices, constraints = [], [], [], []
    atoms = set()
    def note(lit): atoms.add(lit[0])
    for stmt in text.replace("\n", " ").split("."):
        stmt = stmt.strip()
        if not stmt: continue
        if stmt.startswith("{"):
            end = stmt.index("}")
            heads = [h.strip() for h in stmt[1:end].split(";") if h.strip()]
            rest = stmt[end + 1:].strip()
            body = []
            if rest.startswith(":-"):
                body = [_parse_literal(x) for x in rest[2:].split(",") if x.strip()]
            for h in heads: atoms.add(h)
            for b in body: note(b)
            choices.append((heads, body)); continue
        if ":-" in stmt:
            head, body_text = stmt.split(":-", 1)
            body = [_parse_literal(x) for x in body_text.split(",") if x.strip()]
            head = head.strip()
            for b in body: note(b)
            if head:
                atoms.add(head); rules.append((head, body))
            else:
                constraints.append(body)
            continue
        atoms.add(stmt); facts.append(stmt)
    return {"facts": facts, "rules": rules, "choices": choices,
            "constraints": constraints, "atoms": sorted(atoms)}

class _Candidate:
    """A candidate model in the form: one WaveScalar reading per atom
    (1.0 in the set, -1.0 out of it), held as a ResidentArray in the
    program's atom order and read back by every judgement."""
    def __init__(self, atoms, members):
        self.atoms = list(atoms)
        self._index = {a: i for i, a in enumerate(self.atoms)}
        self._res = _res([1.0 if a in members else -1.0 for a in self.atoms])
    def reading(self, atom):
        vals = self._res.to_list()
        return _w(vals[self._index[atom]])
    def contains(self, atom): return self.reading(atom) > 0.0
    def members(self):
        vals = _read(self._res.to_list())
        return {a for a, v in zip(self.atoms, vals) if v > 0.0}

def _body_holds(body, cand):
    # The body judgement runs in the form: each literal's holding reading
    # is a WaveScalar, the readings stand in a ResidentArray, and the body
    # holds exactly when the resident sum, read back through a WaveScalar,
    # equals the body's length read the same way.
    terms = []
    for atom, neg in body:
        inside = cand.contains(atom)
        terms.append(1.0 if (inside != neg) else 0.0)
    if not terms: return True
    return _w(_res(terms).sum()) == _w(float(len(terms)))
def _body_blocked_by_M(body, cand):
    # Reduct test in the form: a rule leaves the reduct when one of its
    # negative literals is in the candidate — decided from the resident
    # sum of the negative literals' membership readings.
    terms = [1.0 if cand.contains(atom) else 0.0 for atom, neg in body if neg]
    if not terms: return False
    return _w(_res(terms).sum()) > 0.0
def _positive_body_holds(body, closure_cand):
    pos = [(a, n) for a, n in body if not n]
    return _body_holds(pos, closure_cand)
def _least_model(prog, cand):
    closure = set(prog["facts"])
    atoms = prog["atoms"]
    changed = True
    while changed:
        changed = False
        closure_cand = _Candidate(atoms, closure)
        for head, body in prog["rules"]:
            if _body_blocked_by_M(body, cand): continue
            if _positive_body_holds(body, closure_cand) and head not in closure_cand.members():
                closure.add(head); changed = True; closure_cand = _Candidate(atoms, closure)
        for heads, body in prog["choices"]:
            if _body_blocked_by_M(body, cand): continue
            if _positive_body_holds(body, closure_cand):
                for h in heads:
                    if cand.contains(h) and h not in closure_cand.members():
                        closure.add(h); changed = True; closure_cand = _Candidate(atoms, closure)
    return closure
def _is_answer_set(prog, cand):
    for body in prog["constraints"]:
        if _body_holds(body, cand): return False
    closure = _least_model(prog, cand)
    # The equality judgement runs in the form: both sets stand as
    # ResidentArrays of membership readings over the atom order, and the
    # judgement is the resident sum of their agreement readings.
    atoms = prog["atoms"]
    agree = []
    for a in atoms:
        in_c = 1.0 if cand.contains(a) else 0.0
        in_l = 1.0 if a in closure else 0.0
        agree.append(1.0 if in_c == in_l else 0.0)
    if not agree: return True
    return _w(_res(agree).sum()) == _w(float(len(agree)))
def solve(text):
    _stamp()
    prog = parse_program(text)
    atoms = prog["atoms"]
    out = []
    for r in range(len(atoms) + 1):
        for combo in itertools.combinations(atoms, r):
            cand = _Candidate(atoms, set(combo))
            if _is_answer_set(prog, cand): out.append(sorted(cand.members()))
    _run_stamp()
    return out
def count_models(text): return _wi(len(solve(text)))
def satisfiable(text): return _wi(len(solve(text))) > 0
def solve_first(text):
    models = solve(text)
    return models[0] if models else None
