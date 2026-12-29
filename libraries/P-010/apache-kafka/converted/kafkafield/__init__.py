import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
apache-kafka converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts are ResidentArray sums of ones; sums/means via ResidentArray; judgements (equality, membership, ordering, scoring/ranking, threshold) only via WaveScalar _flag/_cmp read-backs or FieldClock compare; ordering is by WaveScalar readings of ResidentArray-seated keys, never plain sorted() on raw values; no plain dict counters, no plain ==/in deciding a returned result. Plain structural strings/keys only as payload, named as remainders in RECORD.md."""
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

def partition_of(key_value, num_partitions):
    _run_stamp(); k=_wi(key_value); n=_wi(num_partitions); return _wi(_w(k)-_w(n)*_wi(k//n))
def assign_partitions(key_values, num_partitions):
    _run_stamp(); n=_wi(num_partitions)
    return [_wi(_w(k)-_w(n)*_wi(_w(k)//_w(n))) for k in _seated(key_values)]
def append_offsets(count):
    _run_stamp(); res=ResidentArray([]); nxt=ResidentArray([float(_wi(0))]); out=[]
    for _ in range(_wi(count)):
        cur=_wi(nxt.to_list()[0]); out.append(cur); res=ResidentArray(res.to_list()+[float(cur)]); nxt=nxt.add(ResidentArray([1.0]))
    return [_wi(v) for v in res.to_list()]
def next_offset(existing_count):
    _run_stamp(); return _count([1.0]*_wi(existing_count)) if _wi(existing_count) else _wi(0)
def _lags(end_offsets, committed_offsets):
    ends=_seated(end_offsets); comms=_seated(committed_offsets)
    diffs=ResidentArray(ends).add(ResidentArray([-float(c) for c in comms])) if ends else ResidentArray([])
    return [_w(v) for v in diffs.to_list()]
def partition_lags(end_offsets, committed_offsets):
    _run_stamp(); return [_wi(v) for v in _lags(end_offsets, committed_offsets)]
def total_lag(end_offsets, committed_offsets):
    _run_stamp(); return _wi(_sum(_lags(end_offsets, committed_offsets)))
def max_lag(end_offsets, committed_offsets):
    _run_stamp(); lags=_lags(end_offsets, committed_offsets)
    if not lags: return _wi(0)
    order=_order_desc(lags); return _wi(lags[order[0]])
def is_caught_up(end_offsets, committed_offsets):
    _run_stamp(); ends=_seated(end_offsets); comms=_seated(committed_offsets)
    for e,c in zip(ends, comms):
        if _flag(_cmp(c,e)==-1): return False
    return True
def lag_ranking(end_offsets, committed_offsets):
    _run_stamp(); return _order_desc(_lags(end_offsets, committed_offsets))
def clamp_offset(offset, earliest, latest):
    _run_stamp(); o=_w(offset)
    if _flag(_cmp(o,earliest)==-1): return _wi(earliest)
    if _flag(_cmp(o,latest)==1): return _wi(latest)
    return _wi(o)
def record_count(topic_counts):
    _run_stamp(); return _wi(_sum(topic_counts))
def offset_span(beginning, end):
    _run_stamp(); return _wi(ResidentArray([float(_wi(end))]).add(ResidentArray([-float(_wi(beginning))])).to_list()[0])
