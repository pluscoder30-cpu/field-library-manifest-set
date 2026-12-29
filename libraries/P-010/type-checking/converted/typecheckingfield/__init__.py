import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
typecheckingfield converted, field form. Status: RUN. CONCEPT-BUILT field-native type checking. Kind judgements pass through WaveScalar flag read-backs; counts are ResidentArray sums of ones; sums/means are ResidentArray computations; range and ordering judgements are WaveScalar read-backs; entry runs are FieldClock-stamped."""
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
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def kind_of(v):
    _run_stamp()
    if _flag(isinstance(v,bool)): return "bool"
    if _flag(isinstance(v,int)): return "int"
    if _flag(isinstance(v,float)): return "float"
    if _flag(isinstance(v,str)): return "str"
    if _flag(isinstance(v,list)): return "list"
    if _flag(isinstance(v,dict)): return "dict"
    if _flag(v is None): return "none"
    return "other"
def _kind_is(v,t):
    k=kind_of(v)
    if _flag(t=="number"):
        for cand in ["int","float"]:
            if _flag(k==cand): return True
        return False
    return _flag(k==t)
def check_type(v,t):
    _run_stamp(); return _kind_is(v,t)
def validate_record(rec,schema):
    _run_stamp(); fails=[]
    for f,t in schema.items():
        present=False
        for key in rec.keys():
            if _flag(key==f): present=True
        if _flag(not present): fails.append(1.0)
        elif _flag(not _kind_is(rec[f],t)): fails.append(1.0)
    return _flag(_count(fails)==0)
def count_valid(vals,t):
    _run_stamp(); ones=[1.0 for v in vals if _flag(_kind_is(v,t))]; return _count(ones)
def count_invalid(vals,t):
    _run_stamp(); ones=[1.0 for v in vals if _flag(not _kind_is(v,t))]; return _count(ones)
def all_of_type(vals,t):
    _run_stamp(); return _flag(_count([1.0 for v in vals if _flag(not _kind_is(v,t))])==0)
def any_of_type(vals,t):
    _run_stamp(); return _flag(_count([1.0 for v in vals if _flag(_kind_is(v,t))])>0)
def first_invalid_index(vals,t):
    _run_stamp(); idx_res=ResidentArray([float(_wi(0))])
    for v in vals:
        if _flag(not _kind_is(v,t)): return _wi(idx_res.to_list()[0])
        idx_res=idx_res.add(ResidentArray([1.0]))
    return _wi(-1)
def total_length(vals):
    _run_stamp(); parts=[]
    for v in vals:
        if _flag(isinstance(v,str)): parts.append(_wi(len(v)))
    return _wi(_sum(parts))
def check_range(v,lo,hi):
    _run_stamp(); return _flag(_w(lo)<=_w(v)) and _flag(_w(v)<=_w(hi))
def mean_number(vals):
    _run_stamp()
    if _flag(_count(vals)==0): return _w(0.0)
    return _w(_sum([_w(v) for v in vals])/_count(vals))
def is_sorted_numbers(vals):
    _run_stamp(); fails=[]; prev=None
    for v in vals:
        if _flag(prev is not None):
            if _flag(_w(v)<_w(prev)): fails.append(1.0)
        prev=v
    return _flag(_count(fails)==0)
