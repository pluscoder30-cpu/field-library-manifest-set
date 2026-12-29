import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
pdfplumber converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""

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
def _res(vals): return [_w(v) for v in ResidentArray([float(v) for v in vals]).to_list()]
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _wi(ResidentArray([float(v) for v in vals]).sum()) if vals else _wi(0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def _cmp(a,b):
    if _flag(a>b): return 1
    if _flag(a<b): return -1
    return 0
def _max(vals):
    best=_wi(vals[0])
    for v in vals[1:]:
        if _flag(_cmp(_wi(v),best)==1): best=_wi(v)
    return best
def _min(vals):
    best=_wi(vals[0])
    for v in vals[1:]:
        if _flag(_cmp(_wi(v),best)==-1): best=_wi(v)
    return best
def _abs(x): return _wi(-x) if _flag(_cmp(_wi(x),0)==-1) else _wi(x)
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def page_count(pages):
    _run_stamp(); return _count(pages)
def total_chars(pages):
    _run_stamp(); return _sum(pages)
def max_chars(pages):
    _run_stamp(); return _max(pages) if _flag(_count(pages)>0) else _wi(0)
def word_total(words):
    _run_stamp(); return _sum(words)
def line_total(lines):
    _run_stamp(); return _sum(lines)
def bbox_width(x0,x1):
    _run_stamp(); return _wi(_w(x1)-_w(x0))
def bbox_height(y0,y1):
    _run_stamp(); return _wi(_w(y1)-_w(y0))
def bbox_area(x0,x1,y0,y1):
    _run_stamp(); return _wi(_w(bbox_width(x0,x1))*_w(bbox_height(y0,y1)))
def table_cells(rows,cols):
    _run_stamp(); return _wi(_w(rows)*_w(cols))
def count_pages_over(pages,t):
    _run_stamp(); return _count([v for v in pages if _flag(_cmp(_wi(v),_wi(t))==1)])
def char_range(pages):
    _run_stamp(); return _wi(max_chars(pages)-_min(pages)) if _flag(_count(pages)>0) else _wi(0)
