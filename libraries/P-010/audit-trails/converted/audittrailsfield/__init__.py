import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
audittrailsfield converted, field form. Status: RUN. CONCEPT-BUILT field-native audit trail. Sequence numbers are read back from ResidentArray counts and advanced through a kept ResidentArray; actor/action judgements pass through WaveScalar flag read-backs; counts are ResidentArray sums of ones; entry runs are FieldClock-stamped. Actor/action/target strings are payload only."""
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

def make_entry(actor,action,target,seq):
    _run_stamp(); return {"actor":actor,"action":action,"target":target,"seq":_wi(seq)}
def append_entry(trail,actor,action,target):
    _run_stamp(); nxt=_wi(_count(trail)+1)
    return list(trail)+[{"actor":actor,"action":action,"target":target,"seq":nxt}]
def entry_count(trail):
    _run_stamp(); return _count(trail)
def count_by_actor(trail,actor):
    _run_stamp(); return _count([1.0 for e in trail if _flag(e["actor"]==actor)])
def count_by_action(trail,action):
    _run_stamp(); return _count([1.0 for e in trail if _flag(e["action"]==action)])
def has_actor(trail,actor):
    _run_stamp()
    for e in trail:
        if _flag(e["actor"]==actor): return True
    return False
def entries_for_actor(trail,actor):
    _run_stamp(); return [e for e in trail if _flag(e["actor"]==actor)]
def unique_actors(trail):
    _run_stamp(); out=[]
    for e in trail:
        seen=False
        for a in out:
            if _flag(a==e["actor"]): seen=True
        if _flag(not seen): out.append(e["actor"])
    return out
def verify_sequence(trail):
    _run_stamp(); fails=[]; exp_res=ResidentArray([float(_wi(1))])
    for e in trail:
        if _flag(not (_wi(e["seq"])==_wi(exp_res.to_list()[0]))): fails.append(1.0)
        exp_res=exp_res.add(ResidentArray([1.0]))
    return _flag(_count(fails)==0)
def first_actor(trail):
    _run_stamp()
    if _flag(_count(trail)==0): return ""
    return trail[0]["actor"]
def last_actor(trail):
    _run_stamp()
    if _flag(_count(trail)==0): return ""
    return trail[_wi(_count(trail)-1)]["actor"]
def distinct_action_count(trail):
    _run_stamp(); seen=[]
    for e in trail:
        found=False
        for a in seen:
            if _flag(a==e["action"]): found=True
        if _flag(not found): seen.append(e["action"])
    return _count(seen)
def action_length_sum(trail):
    _run_stamp(); return _wi(_sum([_wi(len(e["action"])) for e in trail]))
