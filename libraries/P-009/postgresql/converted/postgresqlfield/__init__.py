"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
postgresql — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; Catalogue holds kind codes in a kept ResidentArray between counts; ordering judgements compare FieldClock readings."""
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

def pages_for_rows(rows,row_bytes,page_bytes=8192):
    _run_stamp(); rows=_w(rows)
    if rows==0: return 0
    return _wi(math.ceil(_w(rows*_w(row_bytes)/_w(page_bytes))))
def seq_scan_cost(pages,rows,cpu_tuple_cost=0.01,seq_page_cost=1.0):
    _run_stamp(); return _w(_w(pages)*_w(seq_page_cost)+_w(rows)*_w(cpu_tuple_cost))
def index_scan_cost(rows,cpu_index_tuple_cost=0.005,random_page_cost=4.0):
    _run_stamp(); return _w(_w(rows)*_w(cpu_index_tuple_cost)+_w(random_page_cost))
def _kind_codes(entries):
    codes=[]; seen=[]
    for e in entries:
        if e not in seen: seen.append(e)
        codes.append(float(seen.index(e)+1))
    return codes,seen
def catalogue_count(entries,kind):
    _run_stamp(); codes,seen=_kind_codes(entries)
    if kind not in seen: return 0
    target=float(seen.index(kind)+1); return _count([1.0 for c in ResidentArray(codes).to_list() if _w(c)==target])
def aggregate(rows,col,func):
    _run_stamp(); vals=_res([r[col] for r in rows])
    if func=="count": return _count(vals)
    if func=="sum": return _sum(vals)
    if func=="avg": return _w(_sum(vals)/_count(vals)) if vals else _w(0.0)
    if func=="min": return _w(min(vals))
    if func=="max": return _w(max(vals))
    raise ValueError(func)
def group_by(rows,key,col,func):
    _run_stamp(); g={}
    for r in rows: g.setdefault(r[key],[]).append(r)
    return {k: aggregate(v,col,func) for k,v in g.items()}
def distinct_count(rows,col):
    _run_stamp(); seen=[]
    for r in rows:
        if r[col] not in seen: seen.append(r[col])
    return _count(seen)
def limit_offset(rows,limit,offset=0):
    _run_stamp(); lim=_wi(limit); off=_wi(offset); return list(rows)[off:off+lim]
def tuple_width(widths):
    _run_stamp(); return _wi(_sum(widths)+_w(24.0))
class Catalogue:
    def __init__(self,entries):
        self.entries=list(entries); codes,seen=_kind_codes(entries); self._codes=ResidentArray(codes); self._seen=seen
    def count(self,kind):
        if kind not in self._seen: return 0
        target=float(self._seen.index(kind)+1); return _count([1.0 for c in self._codes.to_list() if _w(c)==target])
    def total(self): return _count(self._codes.to_list())
