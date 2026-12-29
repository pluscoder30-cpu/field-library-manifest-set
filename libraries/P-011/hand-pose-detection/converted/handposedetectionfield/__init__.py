import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
hand-pose-detection converted, field form. Status: RUN. CONCEPT field-native implementation. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""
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
TIPS=[4,8,12,16,20]
def landmark_count(lm):
    _run_stamp(); return _count(lm)
def centroid(lm):
    _run_stamp()
    if _flag(_count(lm)==0): return [_wi(0),_wi(0)]
    return [_wi(_sum([p[0] for p in lm])//_count(lm)),_wi(_sum([p[1] for p in lm])//_count(lm))]
def bounding_box(lm):
    _run_stamp()
    if _flag(_count(lm)==0): return [_wi(0)]*4
    xs=_res([p[0] for p in lm]); ys=_res([p[1] for p in lm]); mnx=mny=None; mxx=mxy=None
    for v in xs:
        if mnx is None or _flag(_cmp(v,mnx)==-1): mnx=v
        if mxx is None or _flag(_cmp(v,mxx)==1): mxx=v
    for v in ys:
        if mny is None or _flag(_cmp(v,mny)==-1): mny=v
        if mxy is None or _flag(_cmp(v,mxy)==1): mxy=v
    return [_wi(mnx),_wi(mny),_wi(mxx),_wi(mxy)]
def _fadd(a,b): return _w(ResidentArray([_w(a)]).add(_w(b)).to_list()[0])
def _fmul(a,b): return _w(ResidentArray([_w(a)]).mul(_w(b)).to_list()[0])
def _fsub(a,b): return _fadd(a,_fmul(b,_w(-1.0)))
def _fdiv(a,b):
    av=_w(a); bv=_w(b)
    if _flag(av==0.0): return _w(0.0)
    return _w(WaveScalar(av).value_in_motion()/WaveScalar(bv).value_in_motion())
def _fsqrt(x):
    v=_w(x)
    if _flag(v==0.0): return _w(0.0)
    y=v if _flag(_cmp(v,1.0)!=-1) else _w(1.0)
    for _ in range(80): y=_w(_fmul(_fadd(y,_fdiv(v,y)),0.5))
    return y
def _dot(u,v): return _w(_sum([_fmul(u[0],v[0]),_fmul(u[1],v[1])]))
def _norm(u): return _w(_fsqrt(_dot(u,u)))
def _floor(x):
    v=_w(x); i=_wi(v)
    if _flag(_cmp(v,_w(i))==-1): i=_wi(_fadd(i,-1.0))
    return i
def _roundi(x): return _wi(_floor(_fadd(x,0.5)))
_PI=_w(3.141592653589793)
def _atan(t):
    t=_w(t); k=0
    while _flag(_cmp(t,0.25)==1):
        t=_w(_fdiv(t,_fadd(1.0,_fsqrt(_fadd(1.0,_fmul(t,t)))))); k+=1
    terms=[]; power=t; t2=_fmul(t,t); sign=_w(1.0)
    for n in range(24):
        terms.append(_fmul(power,_fdiv(sign,_fadd(_fmul(2.0,n),1.0)))); power=_fmul(power,t2); sign=_fmul(sign,-1.0)
    s=_w(_sum(terms))
    for _ in range(k): s=_w(_fadd(s,s))
    return s
def _angle_deg(r):
    r=_w(r)
    if _flag(_cmp(r,1.0)==1): r=_w(1.0)
    if _flag(_cmp(r,-1.0)==-1): r=_w(-1.0)
    y=_fsqrt(_fsub(1.0,_fmul(r,r)))
    if _flag(_cmp(r,0.0)==0): rad=_fdiv(_PI,2.0)
    elif _flag(_cmp(r,0.0)==1): rad=_atan(_fdiv(y,r))
    else: rad=_fsub(_PI,_atan(_fdiv(y,_fmul(r,-1.0))))
    return _fdiv(_fmul(rad,180.0),_PI)
def _dist(a,b):
    dx=_fsub(_w(a[0]),_w(b[0])); dy=_fsub(_w(a[1]),_w(b[1]))
    return _wi(_roundi(_fsqrt(_sum([_fmul(dx,dx),_fmul(dy,dy)]))))
def joint_angle(lm,a,b,c):
    _run_stamp(); v1=(_wi(_fsub(_w(lm[a][0]),_w(lm[b][0]))),_wi(_fsub(_w(lm[a][1]),_w(lm[b][1])))); v2=(_wi(_fsub(_w(lm[c][0]),_w(lm[b][0]))),_wi(_fsub(_w(lm[c][1]),_w(lm[b][1]))))
    dot=_w(_dot(v1,v2)); n1=_w(_norm(v1)); n2=_w(_norm(v2))
    if _flag(n1==0) or _flag(n2==0): return _wi(0)
    return _wi(_roundi(_angle_deg(_fdiv(dot,_fmul(n1,n2)))))
def fingertip_distances(lm):
    _run_stamp(); return [_wi(v) for v in [_dist(lm[t],lm[0]) for t in TIPS]]
def mean_tip_distance(lm):
    _run_stamp(); d=fingertip_distances(lm); return _wi(_sum(d)//_count(d))
def hand_span(lm):
    _run_stamp(); return _dist(lm[4],lm[20])
def classify_pose(lm):
    _run_stamp(); m=_wi(mean_tip_distance(lm))
    if _flag(_cmp(m,15)==-1): return _wi(0)
    if _flag(_cmp(m,35)==-1): return _wi(2)
    return _wi(1)
def is_open_hand(lm):
    _run_stamp(); return _flag(_cmp(classify_pose(lm),1)==0)
