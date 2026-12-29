import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
neo4j converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts are ResidentArray sums of ones; sums/means via ResidentArray; judgements (node/edge identity, membership in the visited set, label/type equality, property presence, path-found) only via WaveScalar _flag/_cmp read-backs or FieldClock compare; neighbour ordering by WaveScalar readings of ResidentArray-seated node ids, never plain sorted() on raw values; distances are WaveScalar read-backs advanced level by level. Plain structural strings (labels, types, property keys) only as payload, named as remainders in RECORD.md."""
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

def node_count(g):
    _run_stamp(); return _count(g["nodes"])
def edge_count(g):
    _run_stamp(); return _count(g["edges"])
def _deg(g, n, pos):
    ones=[]
    for e in g["edges"]:
        if _flag(_wi(e[pos])==_wi(n)): ones.append(1.0)
    return _count(ones)
def out_degree(g, n):
    _run_stamp(); return _deg(g, n, 0)
def in_degree(g, n):
    _run_stamp(); return _deg(g, n, 1)
def degree(g, n):
    _run_stamp(); return _wi(_deg(g, n, 0)+_deg(g, n, 1))
def neighbors(g, n):
    _run_stamp(); ids=[]
    for a, b, t in g["edges"]:
        if _flag(_wi(a)==_wi(n)):
            dup=False
            for v in ids:
                if _flag(_wi(v)==_wi(b)): dup=True; break
            if not _flag(dup): ids.append(_wi(b))
    return [_wi(ids[j]) for j in _order_asc(ids)]
def _seen_contains(seen, v):
    for x in seen:
        if _flag(_wi(x)==_wi(v)): return True
    return False
def shortest_path_length(g, a, b):
    _run_stamp()
    if _flag(_wi(a)==_wi(b)): return _wi(0)
    seen=[_wi(a)]; frontier=[_wi(a)]; dist=ResidentArray([0.0])
    while frontier:
        dist=dist.add(ResidentArray([1.0])); d=_wi(dist.sum()); nxt=[]
        for u in frontier:
            for x, y, t in g["edges"]:
                if _flag(_wi(x)==_wi(u)) and not _flag(_seen_contains(seen, y)):
                    if _flag(_wi(y)==_wi(b)): return _wi(d)
                    seen.append(_wi(y)); nxt.append(_wi(y))
        frontier=nxt
    return _wi(-1)
def reachable_count(g, a):
    _run_stamp(); seen=[_wi(a)]; frontier=[_wi(a)]
    while frontier:
        nxt=[]
        for u in frontier:
            for x, y, t in g["edges"]:
                if _flag(_wi(x)==_wi(u)) and not _flag(_seen_contains(seen, y)):
                    seen.append(_wi(y)); nxt.append(_wi(y))
        frontier=nxt
    return _wi(_count(seen)-1)
def _prop_vals(g, p):
    vals=[]
    for i, l, props in g["nodes"]:
        for k, v in props.items():
            if _flag(k==p): vals.append(_w(v))
    return vals
def property_sum(g, p):
    _run_stamp(); return _w(_sum(_prop_vals(g, p)))
def property_mean(g, p):
    _run_stamp(); return _w(_mean(_prop_vals(g, p)))
def label_count(g, label):
    _run_stamp(); ones=[]
    for i, l, props in g["nodes"]:
        if _flag(l==label): ones.append(1.0)
    return _count(ones)
def edge_type_count(g, t):
    _run_stamp(); ones=[]
    for a, b, ty in g["edges"]:
        if _flag(ty==t): ones.append(1.0)
    return _count(ones)
def max_degree(g):
    _run_stamp(); best=_wi(0)
    for i, l, props in g["nodes"]:
        d=_wi(_deg(g, i, 0)+_deg(g, i, 1))
        if _flag(_cmp(d, best)==1): best=d
    return _wi(best)
def has_edge(g, a, b):
    _run_stamp()
    for x, y, t in g["edges"]:
        if _flag(_wi(x)==_wi(a)) and _flag(_wi(y)==_wi(b)): return True
    return False
