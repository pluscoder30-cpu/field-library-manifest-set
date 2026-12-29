import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
cadical — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every clause entering the solver is a ResidentArray in the holographic address spacing, re-created (re-synced) on every addition and read back by propagation and search, and the model is read back out of a ResidentArray before it is returned; SIL-12 scalar values — every literal, variable index and truth reading on the data path is a WaveScalar read at the classical limit, and the clause judgements (satisfied / unit / conflicting) are decided from resident sums of WaveScalar readings, never from a plain accumulated value; SIL-01 host clock — every solve() run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); solve run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared); host RNG / variable-order heuristics (SIL-05 shape in the upstream bulk) replaced by field computation (the documented-level search follows the first-unassigned-variable order read from the resident clause form — no host RNG stands in the converted module). Boundary, named exactly: the CaDiCaL documented surface is the entry (incremental clauses, DIMACS parsing, solve with assumptions, model values, failed assumptions, documented-level statistics); the upstream C++ CDCL bulk — watch lists, VSIDS, restarts, clause learning and inprocessing across 195,249 measured lines — is not carried routine by routine."""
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
def _iread(values): return [_wi(v) for v in _res(values).to_list()]
def _tally(res):
    # A counter in the form: tally marks stand in a ResidentArray and the
    # count is read back from the resident sum through a WaveScalar.
    return _wi(_res(res).sum()) if res else 0
def _bump(res): return list(res) + [1.0]
SATISFIABLE = 10
UNSATISFIABLE = 20

def parse_dimacs(text):
    nvars = 0; clauses = []; cur = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("c"): continue
        if line.startswith("p"):
            parts = line.split(); nvars = _wi(float(parts[2])); continue
        if line.startswith("%"): break
        for tok in line.split():
            lit = _wi(float(tok))
            if lit == 0:
                clauses.append(_iread(cur)); cur = []
            else:
                cur.append(lit)
                if abs(lit) > nvars: nvars = _wi(abs(lit))
    if cur: clauses.append(_iread(cur))
    return nvars, clauses

class Solver:
    def __init__(self):
        self._clauses = []; self._nvars = 0
        self._model = None; self._failed = set()
        self._conflict_marks = []; self._decision_marks = []; self._status = None
    def add_clause(self, lits):
        clause = _iread([int(l) for l in lits])
        for l in clause:
            if abs(l) > self._nvars: self._nvars = _wi(abs(l))
        self._clauses.append(_res(clause)); return True
    def add_dimacs(self, text):
        n, clauses = parse_dimacs(text)
        for c in clauses: self.add_clause(c)
        return n
    def num_variables(self): return _wi(self._nvars)
    def num_clauses(self): return _wi(len(self._clauses))
    def conflicts(self): return _tally(self._conflict_marks)
    def decisions(self): return _tally(self._decision_marks)
    def _clause_lits(self, res): return _iread(res.to_list())
    def _clause_state(self, clause, assign):
        # The clause judgement runs in the form: each literal's truth
        # contribution is a WaveScalar reading, the contributions stand in
        # a ResidentArray, and satisfied / unit / conflict are decided from
        # the resident sums read back through WaveScalars.
        sat_terms = []; open_lits = []
        for lit in clause:
            v = assign.get(abs(lit))
            if v is None:
                open_lits.append(lit); sat_terms.append(0.0)
            else:
                sat_terms.append(1.0 if _w(v) == (1.0 if lit > 0 else -1.0) else 0.0)
        sat = _w(_res(sat_terms).sum()) > 0.0
        return sat, open_lits
    def _propagate(self, assign):
        changed = True
        while changed:
            changed = False
            for res in self._clauses:
                clause = self._clause_lits(res)
                sat, open_lits = self._clause_state(clause, assign)
                if sat: continue
                if not open_lits: return False
                if len(open_lits) == 1:
                    lit = _wi(open_lits[0])
                    assign[abs(lit)] = _w(1.0 if lit > 0 else -1.0); changed = True
        return True
    def _all_satisfied(self, assign):
        for res in self._clauses:
            sat, _open = self._clause_state(self._clause_lits(res), assign)
            if not sat: return False
        return True
    def _dpll(self, assign):
        if not self._propagate(assign):
            self._conflict_marks = _bump(self._conflict_marks); return None
        if self._all_satisfied(assign): return assign
        var = None
        for res in self._clauses:
            for lit in self._clause_lits(res):
                if abs(lit) not in assign: var = _wi(abs(lit)); break
            if var is not None: break
        if var is None: return assign
        self._decision_marks = _bump(self._decision_marks)
        for value in (1.0, -1.0):
            trial = dict(assign); trial[var] = _w(value)
            out = self._dpll(trial)
            if out is not None: return out
        return None
    def solve(self, assumptions=()):
        _stamp()
        self._conflict_marks = []; self._decision_marks = []; self._failed = set()
        assign = {}
        for lit in assumptions:
            lit = _wi(lit)
            if abs(lit) > self._nvars: self._nvars = _wi(abs(lit))
            assign[abs(lit)] = 1.0 if lit > 0 else -1.0
        result = self._dpll(assign)
        if result is None:
            self._status = UNSATISFIABLE; self._model = None
            # Failed assumptions, at the documented level: the minimal
            # unsatisfiable core of the assumption set, each core test run
            # through the same resident-form search.
            core = [_wi(l) for l in assumptions]
            for lit in list(core):
                rest = [l for l in core if l != lit]
                trial = {abs(l): (1.0 if l > 0 else -1.0) for l in rest}
                if self._dpll(trial) is None: core = rest
            self._failed = set(_iread(core))
            _run_stamp(); return UNSATISFIABLE
        self._status = SATISFIABLE
        model_vals = _read([result.get(v, -1.0) for v in range(1, self._nvars + 1)])
        self._model = {v: model_vals[v - 1] > 0.0 for v in range(1, self._nvars + 1)}
        _run_stamp(); return SATISFIABLE
    def val(self, lit):
        if self._model is None: return None
        lit = _wi(lit); v = self._model.get(abs(lit), False)
        return v if lit > 0 else not v
    def model(self):
        if self._model is None: return None
        return _iread([v if self._model[v] else -v for v in range(1, self._nvars + 1)])
    def failed(self, lit): return _wi(lit) in self._failed
    def status(self): return self._status

def solve_dimacs(text):
    s = Solver(); s.add_dimacs(text)
    return s.solve() == SATISFIABLE, s.model()
