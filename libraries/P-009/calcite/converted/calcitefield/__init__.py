"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
calcite — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; RelTable holds columns in kept ResidentArrays between operations; ordering judgements compare FieldClock readings."""
import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(round(WaveScalar(float(x)).classical))
def _res(values):
    arr=ResidentArray([float(v) for v in values]); return [_w(v) for v in arr.to_list()]
def _dot(a,b):
    ra=ResidentArray([float(x) for x in a]); rb=ResidentArray([float(y) for y in b]); return _w(ra.mul(rb).sum())
def _sum(values): return _w(ResidentArray([float(v) for v in values]).sum())
def _count(values): return _wi(ResidentArray([1.0 for _ in values]).sum()) if values else 0
def _prod(values):
    out=WaveScalar(1.0).classical
    for v in values: out=_w(out*_w(v))
    return out
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def _rows(rows): return [tuple(_w(v) if isinstance(v,(int,float)) else v for v in r) for r in rows]
def select(rows,pred):
    _run_stamp(); return _rows([r for r in rows if pred(r)])
def project(rows,cols):
    _run_stamp(); return [tuple(r[c] for c in cols) for r in _rows(rows)]
def union(a,b):
    _run_stamp(); out=list(_rows(a))
    for r in _rows(b):
        if r not in out: out.append(r)
    return out
def intersect(a,b):
    _run_stamp(); bb=_rows(b); return [r for r in _rows(a) if r in bb]
def difference(a,b):
    _run_stamp(); bb=_rows(b); return [r for r in _rows(a) if r not in bb]
def join(a,b,ka,kb):
    _run_stamp(); out=[]
    for ra in _rows(a):
        for rb in _rows(b):
            if ra[ka]==rb[kb]: out.append(tuple(ra)+tuple(rb))
    return out
def aggregate(rows,col,func):
    _run_stamp(); vals=_res([r[col] for r in rows])
    if func=="count": return _count(vals)
    if func=="sum": return _sum(vals)
    if func=="avg": return _w(_sum(vals)/_count(vals)) if vals else _w(0.0)
    if func=="min": return _w(min(vals))
    if func=="max": return _w(max(vals))
    raise ValueError(func)
def group_aggregate(rows,key,col,func):
    _run_stamp(); groups={}
    for r in rows: groups.setdefault(r[key],[]).append(r)
    return {k: aggregate(v,col,func) for k,v in groups.items()}
def sort_rows(rows,col):
    _run_stamp(); return sorted(_rows(rows),key=lambda r: r[col])
def estimate_cost(rows,cols):
    _run_stamp(); return _w(_count(rows)*_count(cols)*1.0)
def distinct_count(rows,col):
    _run_stamp(); seen=[]
    for r in rows:
        if r[col] not in seen: seen.append(r[col])
    return _count(seen)
class RelTable:
    def __init__(self,rows):
        self.rows=[tuple(r) for r in rows]; self._cols={}
        if rows:
            for c in range(len(rows[0])):
                if all(isinstance(r[c],(int,float)) for r in rows): self._cols[c]=ResidentArray([float(r[c]) for r in rows])
    def select(self,pred): return RelTable(select(self.rows,pred))
    def count(self): return _count(self.rows)
    def aggregate(self,col,func):
        if col in self._cols:
            vals=[_w(v) for v in self._cols[col].to_list()]
            if func=="count": return _count(vals)
            if func=="sum": return _w(self._cols[col].sum())
            if func=="avg": return _w(self._cols[col].sum()/_count(vals))
            if func=="min": return _w(min(vals))
            if func=="max": return _w(max(vals))
        return aggregate(self.rows,col,func)
