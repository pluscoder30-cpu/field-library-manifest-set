import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
dulwichfield converted, field form. Status: RUN. Field-form documented surface: Git object/pack quantities. Object ids are rolled through ResidentArray multiply/add steps and read back; sizes pass through WaveScalar and are summed in ResidentArrays; counts are ResidentArray sums of ones; largest/smallest and ordering judgements pass through WaveScalar flag read-backs over resident-kept best values; entry runs are FieldClock-stamped. Bulk Git machinery (full object store, packfile, client/server, porcelain bulk) is not carried, named in RECORD.md."""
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

MOD=1000000007
def _lane(text,seed,mult):
    h=_wi(seed)
    for ch in text:
        stepped=ResidentArray([float(h)]).mul(float(_wi(mult))).add(ResidentArray([float(_wi(ord(ch)))]))
        h=_wi(stepped.to_list()[0]%MOD)
    return h
def object_id(name,otype,size):
    _run_stamp(); text=otype+":"+name
    return "%020x%020x"%(_lane(text,_wi(size),31),_lane(text,_wi(_wi(size)+7),37))
def count_objects(objs):
    _run_stamp(); return _count(objs)
def count_by_type(objs,otype):
    _run_stamp(); return _count([1.0 for o in objs if _flag(o["type"]==otype)])
def total_size(objs):
    _run_stamp(); return _wi(_sum([_wi(o["size"]) for o in objs]))
def mean_size(objs):
    _run_stamp()
    if _flag(_count(objs)==0): return _w(0.0)
    return _w(_sum([_wi(o["size"]) for o in objs])/_count(objs))
def largest_size(objs):
    _run_stamp(); best_res=ResidentArray([float(_wi(0))])
    for o in objs:
        if _flag(_wi(o["size"])>_wi(best_res.to_list()[0])): best_res=ResidentArray([float(_wi(o["size"]))])
    return _wi(best_res.to_list()[0])
def smallest_size(objs):
    _run_stamp(); best_res=None
    for o in objs:
        if _flag(best_res is None): best_res=ResidentArray([float(_wi(o["size"]))])
        elif _flag(_wi(o["size"])<_wi(best_res.to_list()[0])): best_res=ResidentArray([float(_wi(o["size"]))])
    return _wi(best_res.to_list()[0]) if _flag(best_res is not None) else _wi(0)
def has_object(objs,name):
    _run_stamp()
    for o in objs:
        if _flag(o["name"]==name): return True
    return False
def names_of_type(objs,otype):
    _run_stamp(); return [o["name"] for o in objs if _flag(o["type"]==otype)]
def verify_total_size(objs,expected):
    _run_stamp(); return _flag(_wi(_sum([_wi(o["size"]) for o in objs]))==_wi(expected))
def sorted_sizes(objs):
    _run_stamp(); vals=[_wi(o["size"]) for o in objs]; out=[]
    remaining=list(vals)
    while _flag(_count(remaining)>0):
        best_i=0; i_res=ResidentArray([float(_wi(0))])
        for v in remaining:
            if _flag(_wi(v)<_wi(remaining[best_i])): best_i=_wi(i_res.to_list()[0])
            i_res=i_res.add(ResidentArray([1.0]))
        out.append(_wi(remaining[best_i])); remaining.pop(best_i)
    return out
def log_count(objs):
    _run_stamp(); return _count([1.0 for o in objs if _flag(o["type"]=="commit")])
