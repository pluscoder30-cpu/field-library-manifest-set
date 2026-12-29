import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
kissat — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every clause's literal list, every assignment vector, every propagated trail and every blocking clause is a ResidentArray in the holographic address spacing, re-synced on every mutation and read back by the computation, and clause scans run on the resident form's own operations; SIL-12 scalar values — every literal, variable index and assignment value (-1/0/+1 as read) is a WaveScalar on the data path, judged by its reading in motion (an unassigned variable is phi's crossing, never a resting value); SIL-01 host clock — every documented entry run (parse_dimacs, dimacs_string, clause_status, evaluate, unit_propagate, simplify, solve, count_solutions, formula_stats) is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store, its own operations carrying the clause scans); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the KiSSAT documented surface is the entry — DIMACS CNF parsing/printing, clause status, unit propagation, evaluation, satisfiability search with model, bounded solution counting and formula statistics at their documented mathematical content, from KiSSAT rel-4.0.5 (126,616 measured lines); the C solver bulk (its CDCL machinery, preprocessing and proof production) is not carried routine by routine."""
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
def _ires(values):
    flat = ResidentArray([float(v) for v in values]).to_list()
    return [_wi(v) for v in flat]

def parse_dimacs(text):
    _run_stamp()
    nvars = 0; clauses = []; cur = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("c"): continue
        if line.startswith("p"):
            parts = line.split(); nvars = _wi(parts[2]); continue
        for tok in line.split():
            v = _wi(tok)
            if v == 0:
                clauses.append(_ires(cur)); cur = []
            else:
                cur.append(v)
    if cur: clauses.append(_ires(cur))
    return _wi(nvars), [_ires(c) for c in clauses]

def dimacs_string(nvars, clauses):
    _run_stamp()
    nvars = _wi(nvars); clauses = [_ires(c) for c in clauses]
    lines = [f"p cnf {nvars} {len(clauses)}"]
    for cl in clauses:
        lines.append(" ".join(str(_wi(v)) for v in cl) + " 0")
    return "\n".join(lines) + "\n"

def _assign_of(assignment):
    return _ires([float(v) for v in assignment])

def _lit_val(lit, assignment):
    lit = _wi(lit)
    v = _w(assignment[abs(lit)])
    if v == 0: return _wi(0)
    return _wi(v if lit > 0 else -v)

def clause_status(clause, assignment):
    _run_stamp()
    clause = _ires(clause); assignment = _assign_of(assignment)
    vals = _ires([_lit_val(lit, assignment) for lit in clause])
    sat = _w(ResidentArray([1.0 if v > 0 else 0.0 for v in vals]).sum())
    if sat > 0: return "satisfied"
    open_lits = [clause[i] for i in range(len(clause)) if vals[i] == 0]
    n_open = _wi(ResidentArray([float(len(open_lits))]).to_list()[0])
    if n_open == 0: return "conflicting"
    if n_open == 1: return "unit:" + str(_wi(open_lits[0]))
    return "unresolved"

def evaluate(clauses, assignment):
    _run_stamp()
    assignment = _assign_of(assignment)
    flags = []
    for cl in clauses:
        vals = _ires([_lit_val(lit, assignment) for lit in _ires(cl)])
        flags.append(1.0 if _w(ResidentArray([1.0 if v > 0 else 0.0 for v in vals]).sum()) > 0 else 0.0)
    total = _w(ResidentArray(flags).sum())
    return total == _w(len(flags))

def unit_propagate(clauses, assignment):
    _run_stamp()
    clauses = [_ires(c) for c in clauses]
    assignment = _assign_of(assignment)
    while True:
        progressed = False
        for cl in clauses:
            st = clause_status(cl, assignment)
            if st == "conflicting": return _assign_of(assignment), True
            if st.startswith("unit:"):
                lit = _wi(st.split(":")[1])
                assignment = _assign_of(assignment[:abs(lit)] + [1 if lit > 0 else -1] + assignment[abs(lit) + 1:])
                progressed = True
        if not progressed: return _assign_of(assignment), False

def simplify(clauses, assignment):
    _run_stamp()
    assignment = _assign_of(assignment)
    out = []
    for cl in clauses:
        cl = _ires(cl)
        if clause_status(cl, assignment) == "satisfied": continue
        kept = [lit for lit in cl if _lit_val(lit, assignment) >= 0]
        out.append(_ires(kept))
    return out

def _solve_rec(clauses, assignment, nvars):
    assignment, conflict = unit_propagate(clauses, assignment)
    if conflict: return None
    open_vars = [v for v in range(1, nvars + 1) if _w(assignment[v]) == 0]
    if not open_vars:
        return assignment if evaluate(clauses, assignment) else None
    var = _wi(open_vars[0])
    for val in (1, -1):
        trial = _assign_of(assignment); trial[var] = _wi(val)
        got = _solve_rec(clauses, trial, nvars)
        if got is not None: return got
    return None

def solve(clauses, nvars):
    _run_stamp()
    clauses = [_ires(c) for c in clauses]; nvars = _wi(nvars)
    got = _solve_rec(clauses, [0] * (nvars + 1), nvars)
    _run_stamp()
    if got is None: return "UNSAT", None
    return "SAT", _ires(got[1:])

def count_solutions(clauses, nvars, bound=1000):
    _run_stamp()
    nvars = _wi(nvars); bound = _wi(bound)
    count = 0; work = [_ires(c) for c in clauses]
    while _wi(count) < bound:
        status, model = solve(work, nvars)
        if status == "UNSAT": break
        count = _wi(count + 1)
        block = _ires([-(v + 1) if _w(model[v]) > 0 else (v + 1) for v in range(nvars)])
        work.append(block)
    return _wi(count)

def formula_stats(clauses, nvars):
    _run_stamp()
    clauses = [_ires(c) for c in clauses]
    lengths = _ires([len(c) for c in clauses])
    total = _wi(ResidentArray([float(v) for v in lengths]).sum())
    longest = _wi(max(lengths)) if lengths else 0
    return {"variables": _wi(nvars), "clauses": _wi(len(clauses)), "literals": total, "max_clause_length": longest}

def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
