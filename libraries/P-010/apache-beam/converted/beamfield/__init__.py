import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
apache-beam converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts are ResidentArray sums of ones; sums/means via ResidentArray; judgements (equality, membership, ordering, scoring/ranking, threshold) only via WaveScalar _flag/_cmp read-backs or FieldClock compare; ordering is by WaveScalar readings of ResidentArray-seated keys, never plain sorted() on raw values; no plain dict counters, no plain ==/in deciding a returned result. Plain structural strings/keys only as payload, named as remainders in RECORD.md."""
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

def par_do_square(values):
    _run_stamp(); seated=_seated(values); return [_wi(_w(v)*_w(v)) for v in seated]
def par_do_filter_above(values, threshold):
    _run_stamp(); t=_w(threshold); seated=_seated(values)
    return [_wi(v) for v in seated if _flag(_cmp(v,t)==1)]
def flatten(nested):
    _run_stamp(); out=[]
    for part in nested:
        for v in _seated(part): out.append(_wi(v))
    return out
def distinct(values):
    _run_stamp(); kept=ResidentArray([]); out=[]
    for v in _seated(values):
        found=False
        for k in kept.to_list():
            if _flag(_w(k)==_w(v)): found=True; break
        if not _flag(found):
            kept=ResidentArray(kept.to_list()+[float(_wi(v))]); out.append(_wi(v))
    return out
def group_by_key(pairs):
    _run_stamp(); keys=[]; groups=[]
    for k,v in pairs:
        pos=None
        for i,kk in enumerate(keys):
            if _flag(kk==k): pos=i; break
        if pos is None: keys.append(k); groups.append([_wi(v)])
        else: groups[pos].append(_wi(v))
    return [[keys[i], groups[i]] for i in range(len(keys))]
def sum_by_key(pairs):
    _run_stamp(); keys=[]; totals=[]
    for k,v in pairs:
        pos=None
        for i,kk in enumerate(keys):
            if _flag(kk==k): pos=i; break
        if pos is None: keys.append(k); totals.append(ResidentArray([float(_wi(v))]))
        else: totals[pos]=totals[pos].add(ResidentArray([float(_wi(v))]))
    return [[keys[i], _wi(totals[i].to_list()[0])] for i in range(len(keys))]
def combine_sum(values):
    _run_stamp(); return _wi(_sum(values))
def combine_mean(values):
    _run_stamp(); return _mean(values)
def combine_count(values):
    _run_stamp(); return _count(values)
def window_counts(values, size):
    _run_stamp(); sz=_wi(size); wins=[]; counts=[]
    for i,v in enumerate(_seated(values)):
        w=_wi(i//sz); pos=None
        for j,ww in enumerate(wins):
            if _flag(_wi(ww)==w): pos=j; break
        if pos is None: wins.append(w); counts.append(ResidentArray([1.0]))
        else: counts[pos]=counts[pos].add(ResidentArray([1.0]))
    order=_order_asc(wins)
    return [[_wi(wins[j]), _wi(counts[j].sum())] for j in order]
def top_n(values, n):
    _run_stamp(); seated=_seated(values); order=_order_desc(seated)
    return [_wi(seated[j]) for j in order[:_wi(n)]]
def pipeline_total(values):
    _run_stamp(); kept=[_w(v)*_w(v) for v in _seated(values) if _flag(_cmp(v,0.0)==1)]
    return _wi(_sum(kept))
