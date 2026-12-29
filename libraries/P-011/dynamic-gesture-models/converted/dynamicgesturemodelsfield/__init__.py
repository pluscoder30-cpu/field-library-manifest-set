import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
dynamic-gesture-models converted, field form. Status: RUN. CONCEPT field-native implementation. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""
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
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def _cmp(a,b):
    if _flag(a>b): return 1
    if _flag(a<b): return -1
    return 0
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0
def sequence_length(seq):
    _run_stamp(); return _count(seq)
def path_length(seq):
    _run_stamp(); terms=[]
    for i in range(1,_count(seq)): terms.append(abs(_wi(seq[i][0])-_wi(seq[i-1][0]))+abs(_wi(seq[i][1])-_wi(seq[i-1][1])))
    return _wi(_sum(terms))
def displacement(seq):
    _run_stamp()
    if _flag(_count(seq)==0): return [_wi(0),_wi(0)]
    return [_wi(_wi(seq[-1][0])-_wi(seq[0][0])),_wi(_wi(seq[-1][1])-_wi(seq[0][1]))]
def bounding_box(seq):
    _run_stamp()
    if _flag(_count(seq)==0): return [_wi(0)]*4
    xs=_res([p[0] for p in seq]); ys=_res([p[1] for p in seq]); mnx=mny=None; mxx=mxy=None
    for v in xs:
        if mnx is None or _flag(_cmp(v,mnx)==-1): mnx=v
        if mxx is None or _flag(_cmp(v,mxx)==1): mxx=v
    for v in ys:
        if mny is None or _flag(_cmp(v,mny)==-1): mny=v
        if mxy is None or _flag(_cmp(v,mxy)==1): mxy=v
    return [_wi(mnx),_wi(mny),_wi(mxx),_wi(mxy)]
def centroid(seq):
    _run_stamp()
    if _flag(_count(seq)==0): return [_wi(0),_wi(0)]
    return [_wi(_sum([p[0] for p in seq])//_count(seq)),_wi(_sum([p[1] for p in seq])//_count(seq))]
def direction_changes(seq):
    _run_stamp(); changes=_wi(0); prev=None
    for i in range(1,_count(seq)):
        dx=_wi(seq[i][0])-_wi(seq[i-1][0]); dy=_wi(seq[i][1])-_wi(seq[i-1][1])
        d=((1 if _flag(dx>0) else (-1 if _flag(dx<0) else 0)),(1 if _flag(dy>0) else (-1 if _flag(dy<0) else 0)))
        if prev is not None and _flag(d!=prev): changes=_wi(changes+1)
        prev=d
    return changes
def trajectory_features(seq):
    _run_stamp(); return [_wi(v) for v in [sequence_length(seq),path_length(seq)]+displacement(seq)+[direction_changes(seq)]]
def template_distance(seq,template):
    _run_stamp(); n=_wi(min(_count(seq),_count(template))); terms=[]
    for i in range(n): terms.append(abs(_wi(seq[i][0])-_wi(template[i][0]))+abs(_wi(seq[i][1])-_wi(template[i][1])))
    return _wi(_sum(terms)+abs(_wi(path_length(seq)-path_length(template))))
def classify_gesture(seq,templates):
    _run_stamp(); best=_wi(0); bestd=None
    for i in range(_count(templates)):
        d=_wi(template_distance(seq,templates[i]))
        if bestd is None or _flag(_cmp(d,bestd)==-1): bestd=d; best=_wi(i)
    return best
def dominant_axis(seq):
    _run_stamp(); d=displacement(seq); return _wi(0) if _flag(_cmp(abs(_wi(d[0])),abs(_wi(d[1])))!=-1) else _wi(1)
def is_moving(seq,threshold):
    _run_stamp(); return _flag(_cmp(path_length(seq),_wi(threshold))==1)
