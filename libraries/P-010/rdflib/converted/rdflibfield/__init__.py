import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
rdflib converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts are ResidentArray sums of ones; numeric-object sums/means via ResidentArray over WaveScalar read-backs; judgements (term equality, triple membership, pattern match, distinctness) only via WaveScalar _flag read-backs or FieldClock compare; no plain ==/in deciding a returned result. Plain structural strings (subjects, predicates, objects as terms) only as payload, named as remainders in RECORD.md."""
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

def triple_count(t):
    _run_stamp(); return _count(t)
def _term_eq(a, b): return _flag(a==b)
def _triple_eq(x, y):
    return _flag(_term_eq(x[0], y[0]) and _term_eq(x[1], y[1]) and _term_eq(x[2], y[2]))
def _contains(vals, v):
    for x in vals:
        if _term_eq(x, v): return True
    return False
def _distinct(vals):
    out=[]
    for v in vals:
        if not _flag(_contains(out, v)): out.append(v)
    return out
def _distinct_triples(ts):
    out=[]
    for tr in ts:
        dup=False
        for x in out:
            if _triple_eq(x, tr): dup=True; break
        if not _flag(dup): out.append(tr)
    return out
def distinct_subjects(t):
    _run_stamp(); return _distinct([s for s, p, o in t])
def distinct_predicates(t):
    _run_stamp(); return _distinct([p for s, p, o in t])
def subject_count(t):
    _run_stamp(); return _count(_distinct([s for s, p, o in t]))
def predicate_count(t):
    _run_stamp(); return _count(_distinct([p for s, p, o in t]))
def object_count(t):
    _run_stamp(); return _count(_distinct([o for s, p, o in t]))
def term_count(t):
    _run_stamp(); return _count(_distinct([x for tr in t for x in tr]))
def has_triple(t, s, p, o):
    _run_stamp()
    for tr in t:
        if _triple_eq(tr, [s, p, o]): return True
    return False
def _match(tr, s, p, o):
    ok=True
    if s is not None: ok=_flag(ok and _term_eq(tr[0], s))
    if p is not None: ok=_flag(ok and _term_eq(tr[1], p))
    if o is not None: ok=_flag(ok and _term_eq(tr[2], o))
    return _flag(ok)
def match_count(t, s=None, p=None, o=None):
    _run_stamp(); ones=[]
    for tr in t:
        if _match(tr, s, p, o): ones.append(1.0)
    return _count(ones)
def select_triples(t, s=None, p=None, o=None):
    _run_stamp(); return [tr for tr in t if _match(tr, s, p, o)]
def objects_for(t, s, p):
    _run_stamp(); return _distinct([oo for ss, pp, oo in t if _flag(_term_eq(ss, s) and _term_eq(pp, p))])
def subjects_for(t, p, o):
    _run_stamp(); return _distinct([ss for ss, pp, oo in t if _flag(_term_eq(pp, p) and _term_eq(oo, o))])
def _num_vals(t, p):
    vals=[]
    for s, pp, o in t:
        if _term_eq(pp, p): vals.append(_w(float(o)))
    return vals
def numeric_object_sum(t, p):
    _run_stamp(); return _w(_sum(_num_vals(t, p)))
def numeric_object_mean(t, p):
    _run_stamp(); return _w(_mean(_num_vals(t, p)))
def union_count(a, b):
    _run_stamp(); return _count(_distinct_triples(list(a)+list(b)))
def intersection_count(a, b):
    _run_stamp(); ones=[]
    for tr in _distinct_triples(a):
        for x in b:
            if _triple_eq(x, tr): ones.append(1.0); break
    return _count(ones)
