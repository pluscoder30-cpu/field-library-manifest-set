import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
hashchainedrecordsfield converted, field form. Status: RUN. CONCEPT-BUILT field-native hash-chained records. Each hash step passes through a ResidentArray multiply/add and is read back (SIL-10 chain identity in field form); the previous-hash state lives in a kept ResidentArray; chain judgements pass through WaveScalar flag read-backs; counts and sums are ResidentArray computations; entry runs are FieldClock-stamped."""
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
def _roll(payload,prev_hash):
    h=_wi(prev_hash)
    for ch in payload:
        stepped=ResidentArray([float(h)]).mul(31.0).add(ResidentArray([float(_wi(ord(ch)))]))
        h=_wi(stepped.to_list()[0]%MOD)
    return h
def record_hash(payload,prev_hash):
    _run_stamp(); return _roll(payload,prev_hash)
def build_chain(payloads):
    _run_stamp(); out=[]; prev_res=ResidentArray([float(_wi(0))])
    for p in payloads:
        prev=_wi(prev_res.to_list()[0]); h=_roll(p,prev)
        out.append({"payload":p,"prev":prev,"hash":h}); prev_res=ResidentArray([float(h)])
    return out
def chain_length(chain):
    _run_stamp(); return _count(chain)
def verify_chain(chain):
    _run_stamp(); fails=[]; prev_res=ResidentArray([float(_wi(0))])
    for r in chain:
        prev=_wi(prev_res.to_list()[0])
        if _flag(not (_wi(r["prev"])==prev)): fails.append(1.0)
        if _flag(not (_wi(r["hash"])==_roll(r["payload"],prev))): fails.append(1.0)
        prev_res=ResidentArray([float(_wi(r["hash"]))])
    return _flag(_count(fails)==0)
def tamper_index(chain):
    _run_stamp(); idx_res=ResidentArray([float(_wi(0))]); prev_res=ResidentArray([float(_wi(0))])
    for r in chain:
        prev=_wi(prev_res.to_list()[0])
        bad=_flag(not (_wi(r["prev"])==prev)) or _flag(not (_wi(r["hash"])==_roll(r["payload"],prev)))
        if _flag(bad): return _wi(idx_res.to_list()[0])
        prev_res=ResidentArray([float(_wi(r["hash"]))]); idx_res=idx_res.add(ResidentArray([1.0]))
    return _wi(-1)
def head_hash(chain):
    _run_stamp()
    if _flag(_count(chain)==0): return _wi(0)
    return _wi(chain[_wi(_count(chain)-1)]["hash"])
def total_payload_length(chain):
    _run_stamp(); return _wi(_sum([_wi(len(r["payload"])) for r in chain]))
def count_payload(chain,payload):
    _run_stamp(); return _count([1.0 for r in chain if _flag(r["payload"]==payload)])
def chain_hash_sum(chain):
    _run_stamp(); return _wi(_sum([_wi(r["hash"]) for r in chain]))
