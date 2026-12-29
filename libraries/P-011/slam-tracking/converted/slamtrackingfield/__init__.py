import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
slam-tracking converted, field form. Status: RUN. CONCEPT field-native implementation. All principal quantities enter WaveScalar/ResidentArray and are read back; counts and sums are ResidentArray forms; judgements only via WaveScalar flag/cmp read-backs or FieldClock compare."""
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
def pose_count(poses):
    _run_stamp(); return _count(poses)
def trajectory_length(poses):
    _run_stamp(); terms=[]
    for i in range(1,_count(poses)): terms.append(abs(_wi(poses[i][0])-_wi(poses[i-1][0]))+abs(_wi(poses[i][1])-_wi(poses[i-1][1])))
    return _wi(_sum(terms))
def final_pose(poses):
    _run_stamp()
    if _flag(_count(poses)==0): return [_wi(0)]*3
    return [_wi(v) for v in list(poses[-1])]
def net_rotation(poses):
    _run_stamp()
    if _flag(_count(poses)==0): return _wi(0)
    return _wi(_wi(poses[-1][2])-_wi(poses[0][2]))
def landmark_map(obs):
    _run_stamp(); map_res=ResidentArray([])
    for row in obs:
        oid=_wi(row[0]); x=_wi(row[1]); y=_wi(row[2])
        cur=[_wi(v) for v in map_res.to_list()]
        seen_ids=[cur[j] for j in range(0,_count(cur),3)] if cur else []
        if _flag(_count([1 for v in seen_ids if _flag(_wi(v)==oid)])==0):
            map_res=ResidentArray([float(v) for v in cur+[_wi(oid),_wi(x),_wi(y)]])
    cur=[_wi(v) for v in map_res.to_list()]
    ids=[cur[j] for j in range(0,_count(cur),3)] if cur else []
    remaining=[_wi(v) for v in _res(ids)] if ids else []
    ordered=[]
    while remaining:
        best=_wi(remaining[0]); bi=0
        for i in range(1,_count(remaining)):
            if _flag(_cmp(_wi(remaining[i]),best)==-1): best=_wi(remaining[i]); bi=_wi(i)
        ordered.append(_wi(best)); remaining=[v for j,v in enumerate(remaining) if not _flag(_wi(j)==_wi(bi))]
    flat_out=[]
    for oid in ordered:
        for j in range(0,_count(cur),3):
            if _flag(_wi(cur[j])==_wi(oid)): flat_out=flat_out+[_wi(cur[j]),_wi(cur[j+1]),_wi(cur[j+2])]
    rb=[_wi(v) for v in ResidentArray([float(v) for v in flat_out]).to_list()] if flat_out else []
    return [[rb[j],rb[j+1],rb[j+2]] for j in range(0,_count(rb),3)] if rb else []
def map_size(obs):
    _run_stamp(); return _count(landmark_map(obs))
def landmark_centroid(obs):
    _run_stamp(); m=landmark_map(obs)
    if _flag(_count(m)==0): return [_wi(0),_wi(0)]
    return [_wi(_sum([p[1] for p in m])//_count(m)),_wi(_sum([p[2] for p in m])//_count(m))]
def mean_step(poses):
    _run_stamp()
    if _flag(_cmp(_count(poses),2)==-1): return _wi(0)
    return _wi(trajectory_length(poses)//(_count(poses)-1))
def tracking_judgement(poses,max_step):
    _run_stamp(); best=_wi(0)
    for i in range(1,_count(poses)):
        s=_wi(abs(_wi(poses[i][0])-_wi(poses[i-1][0]))+abs(_wi(poses[i][1])-_wi(poses[i-1][1])))
        if _flag(_cmp(s,best)==1): best=s
    return _wi(1) if _flag(_cmp(best,_wi(max_step))!=1) else _wi(0)
def loop_closure_detected(poses,threshold):
    _run_stamp()
    if _flag(_cmp(_count(poses),2)==-1): return False
    d=_wi(abs(_wi(poses[-1][0])-_wi(poses[0][0]))+abs(_wi(poses[-1][1])-_wi(poses[0][1])))
    return _flag(_cmp(d,_wi(threshold))!=1)
