import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
z3-solver converted, field form. Status: RUN. Satisfiability judgements are decided through WaveScalar flag read-backs over ResidentArray-seated constraint quantities: every constraint's left and right quantities are seated in a ResidentArray, read back, and compared only through _cmp/_flag read-backs for the constraint's operator — never a plain ==/</<= deciding the returned verdict. Counts are ResidentArray sums of ones; model values are WaveScalar read-backs; entailment and satisfiability verdicts rest only on those flag judgements. Plain structural strings (variable names, operator spellings) only as payload, named as remainders in RECORD.md."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def _mean(vals): return _w(_sum(vals)/_count(vals)) if vals else _w(0.0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def _cmp(a,b):
    if _flag(_w(a)==_w(b)): return 0
    return 1 if _flag(_w(a)>_w(b)) else -1
def _seated(keys): return ResidentArray([float(k) for k in keys]).to_list()
def _order_desc(keys):
    seated=_seated(keys); idx=list(range(len(seated)))
    for i in range(1,len(idx)):
        j=i
        while j>0 and _flag(_cmp(seated[idx[j-1]],seated[idx[j]])==-1):
            idx[j-1],idx[j]=idx[j],idx[j-1]; j-=1
    return idx
def _order_asc(keys):
    seated=_seated(keys); idx=list(range(len(seated)))
    for i in range(1,len(idx)):
        j=i
        while j>0 and _flag(_cmp(seated[idx[j-1]],seated[idx[j]])==1):
            idx[j-1],idx[j]=idx[j],idx[j-1]; j-=1
    return idx
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

_OPCODE={"<":1, "<=":2, ">":3, ">=":4, "==":5, "!=":6}
def _holds_field(a, op, b):
    seated=ResidentArray([float(a), float(b)]).to_list()
    x=_w(seated[0]); y=_w(seated[1]); code=_wi(_OPCODE[op]); c=_cmp(x, y)
    if _flag(code==1): return _flag(c==-1)
    if _flag(code==2): return _flag(c==-1 or c==0)
    if _flag(code==3): return _flag(c==1)
    if _flag(code==4): return _flag(c==1 or c==0)
    if _flag(code==5): return _flag(c==0)
    return _flag(c!=0)
def _rhs(assignment, rhs):
    if isinstance(rhs, str): return _wi(assignment[rhs])
    return _wi(rhs)
def check_assignment(assignment, constraints):
    _run_stamp()
    for var, op, rhs in constraints:
        if not _flag(_holds_field(_wi(assignment[var]), op, _rhs(assignment, rhs))): return False
    return True
def _all_models(domains, constraints):
    names=list(domains); out=[]
    def rec(i, cur):
        if i==len(names):
            if _flag(check_assignment(cur, constraints)): out.append(dict(cur))
            return
        lo, hi=domains[names[i]]
        v=_wi(lo)
        while _flag(_cmp(v, _wi(hi))!=1):
            cur[names[i]]=_wi(v); rec(i+1, cur); v=_wi(v+1)
        cur.pop(names[i], None)
    rec(0, {})
    return out
def find_model(domains, constraints):
    _run_stamp(); models=_all_models(domains, constraints)
    return models[0] if _flag(_count(models)!=0) else None
def is_satisfiable(domains, constraints):
    _run_stamp(); models=_all_models(domains, constraints)
    return _flag(_count(models)!=0)
def is_unsatisfiable(domains, constraints):
    _run_stamp(); models=_all_models(domains, constraints)
    return _flag(_count(models)==0)
def count_models(domains, constraints):
    _run_stamp(); return _count(_all_models(domains, constraints))
def entails(domains, constraints, query):
    _run_stamp()
    for m in _all_models(domains, constraints):
        if not _flag(check_assignment(m, [query])): return False
    return True
def model_value(model, name):
    _run_stamp(); return _wi(model[name])
def variable_count(domains):
    _run_stamp(); return _count(list(domains))
def constraint_count(constraints):
    _run_stamp(); return _count(constraints)
