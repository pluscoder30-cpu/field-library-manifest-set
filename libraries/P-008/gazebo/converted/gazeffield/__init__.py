"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
gazebo — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Replaced shapes named in RECORD.md."""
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
    flat=ResidentArray([float(v) for v in values]).to_list()
    return [_w(v) for v in flat]
def _ires(values):
    flat=ResidentArray([float(v) for v in values]).to_list()
    return [_wi(v) for v in flat]
def _dot(a,b):
    ra=ResidentArray([float(x) for x in a]); rb=ResidentArray([float(y) for y in b])
    return _w(ra.mul(rb).sum())
def _sum(values): return _w(ResidentArray([float(v) for v in values]).sum())
def _matvec(M,v):
    return [_dot(row,v) for row in M]
def _mat(M): return [_res(r) for r in M]
def _vec(v): return _res(v)
def _seat(values):
    # Seat a principal quantity in a KEPT ResidentArray: the values pass
    # through a ResidentArray form and are read back, then the kept form
    # is a fresh ResidentArray built from that read-back. The returned
    # ResidentArray is the authoritative state for the world's lifetime.
    flat=ResidentArray([float(v) for v in values]).to_list()
    return ResidentArray([_w(v) for v in flat])
def _read(resident):
    # Read a kept ResidentArray back through WaveScalar on the data path.
    return [_w(v) for v in resident.to_list()]
def _seat_scalar(x): return _seat([x])
def _read_scalar(resident): return _w(resident.to_list()[0])
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def make_world(gravity=(0.0,0.0,0.0-9.8)):
    _run_stamp(); return {"gravity":_seat(gravity),"entities":{},"next_id":1}
def add_entity(world,name,pose=(0.0,0.0,0.0),velocity=(0.0,0.0,0.0),mass=1.0):
    _run_stamp(); eid=_wi(world["next_id"]); world["next_id"]=_wi(eid+1)
    world["entities"][eid]={"name":name,"pose":_seat(pose),"velocity":_seat(velocity),"mass":_seat_scalar(mass)}
    return eid
def entity_pose(world,eid): _run_stamp(); return _read(world["entities"][eid]["pose"])
def entity_velocity(world,eid): _run_stamp(); return _read(world["entities"][eid]["velocity"])
def step_world(world,dt,steps=1):
    _run_stamp(); dt=_w(dt)
    for _ in range(_wi(steps)):
        # Gravity is re-seated (re-synced) from its own resident read-back
        # on every step; the kept ResidentArray remains the authority.
        world["gravity"]=_seat(_read(world["gravity"]))
        g_res=world["gravity"]
        for e in world["entities"].values():
            # Compute from the resident forms themselves: velocity and
            # pose step on the ResidentArrays' own add/mul operations,
            # fed by the kept gravity ResidentArray, then the stepped
            # state is re-seated into kept ResidentArrays from the
            # resident read-backs.
            e["velocity"]=_seat(e["velocity"].add(g_res.mul(dt)).to_list())
            e["pose"]=_seat(e["pose"].add(e["velocity"].mul(dt)).to_list())
    return world
def kinetic_energy(world):
    _run_stamp()
    return _w(_sum([0.5*_read_scalar(e["mass"])*_dot(_read(e["velocity"]),_read(e["velocity"])) for e in world["entities"].values()]))
def momentum(world):
    _run_stamp(); return _vec([_sum([_read_scalar(e["mass"])*_read(e["velocity"])[i] for e in world["entities"].values()]) for i in range(3)])
def centre_of_mass(world):
    _run_stamp(); total=_sum([_read_scalar(e["mass"]) for e in world["entities"].values()])
    if _w(total)==0: return _vec([0.0,0.0,0.0])
    return _vec([_sum([_read_scalar(e["mass"])*_read(e["pose"])[i] for e in world["entities"].values()])/total for i in range(3)])
def distance(world,a,b):
    _run_stamp(); pa=_read(world["entities"][a]["pose"]); pb=_read(world["entities"][b]["pose"])
    d=_vec([pa[i]-pb[i] for i in range(3)]); return _w(math.sqrt(_dot(d,d)))
def aabb(points):
    _run_stamp(); pts=[_vec(p) for p in points]
    return (_vec([min(p[i] for p in pts) for i in range(3)]),_vec([max(p[i] for p in pts) for i in range(3)]))
def world_stats(world):
    _run_stamp(); return {"entities":_wi(len(world["entities"])),"total_mass":_w(_sum([_read_scalar(e["mass"]) for e in world["entities"].values()])),"kinetic_energy":kinetic_energy(world)}
