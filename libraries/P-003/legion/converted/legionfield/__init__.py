
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""Legion task/region core documented surface — converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan, P-003 section 6): SIL-07 value arrays (295 sample hits) — region field data are ResidentArrays in the holographic store; SIL-04 thread/lock form (26) — task launch bookkeeping is ordered by field stamps on the field clock; SIL-12 scalar values (494) — field values and extents are WaveScalars. Boundary, named exactly: the Legion task/region surface in field form — the Realm runtime beneath it is not converted and stands as the boundary."""
import itertools
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
READ_ONLY="READ_ONLY"; READ_WRITE="READ_WRITE"; WRITE_ONLY="WRITE_ONLY"; WRITE_DISCARD="WRITE_DISCARD"
EXCLUSIVE="EXCLUSIVE"; ATOMIC="ATOMIC"; SIMULTANEOUS="SIMULTANEOUS"
def _points(extents): return list(itertools.product(*[range(e) for e in extents]))
def _flat(extents, pt):
    off=0
    for i,e in zip(pt,extents): off=off*e+i
    return off
class IndexSpace:
    def __init__(self, extents): self._ext=tuple(int(WaveScalar(float(e)).classical) for e in extents)
    def extents(self): return self._ext
    def size(self):
        n=1
        for e in self._ext: n*=e
        return n
    def points(self): return _points(self._ext)
    def contains(self, pt): return all(0<=x<e for x,e in zip(pt,self._ext))
class FieldSpace:
    def __init__(self): self._fields=[]; self._names={}
    def allocate_field(self, name, size=8):
        fid=len(self._fields); self._fields.append((str(name),int(size))); self._names[str(name)]=fid; return fid
    def field_id(self, name): return self._names[str(name)]
    def field_name(self, fid): return self._fields[fid][0]
    def num_fields(self): return len(self._fields)
class LogicalRegion:
    def __init__(self, ispace, fspace):
        self._is=ispace; self._fs=fspace; self._data={}
        FIELD_STORE.register("legion-region", self)
    def index_space(self): return self._is
    def field_space(self): return self._fs
    def _col(self, fid):
        if fid not in self._data: self._data[fid]=ResidentArray([0.0]*self._is.size())
        return self._data[fid].to_list()
    def _set_col(self, fid, vals): self._data[fid]=ResidentArray(vals)
class LogicalPartition:
    def __init__(self, region, subs): self._region=region; self._subs=subs
    def num_subregions(self): return len(self._subs)
    def get_subregion(self, color): return self._subs[color]
    def colors(self): return sorted(self._subs)
class Accessor:
    def __init__(self, region, fid, priv=READ_WRITE): self._r=region; self._f=fid; self.privilege=priv
    def read(self, pt): return self._r._col(self._f)[_flat(self._r.index_space().extents(), tuple(pt))]
    def write(self, pt, v):
        vals=self._r._col(self._f); vals[_flat(self._r.index_space().extents(), tuple(pt))]=WaveScalar(float(v)).classical; self._r._set_col(self._f, vals)
def region_accessor(region, fid, priv=READ_WRITE): return Accessor(region, fid, priv)
class Future:
    def __init__(self, value): self._v=value
    def get_result(self): return self._v
class Runtime:
    def __init__(self):
        self._tasks={}; self._next=1; self._regions=[]; self._clock=FieldClock(); self._stamps=[]
        FIELD_STORE.register("legion-runtime", self)
    def launch_stamps(self): return list(self._stamps)
    def create_index_space(self, extents): return IndexSpace(extents)
    def create_field_space(self): return FieldSpace()
    def create_logical_region(self, ispace, fspace):
        r=LogicalRegion(ispace,fspace); self._regions.append(r); return r
    def destroy_logical_region(self, region):
        if region in self._regions: self._regions.remove(region)
    def num_live_regions(self): return len(self._regions)
    def equal_partition(self, region, ncolors):
        pts=region.index_space().points(); subs={}
        for c in range(int(ncolors)): subs[c]=_SubRegion(region, [p for i,p in enumerate(pts) if i % int(ncolors)==c])
        return LogicalPartition(region, subs)
    def register_task(self, name, fn):
        tid=self._next; self._next+=1; self._tasks[tid]=(str(name),fn); return tid
    def task_name(self, tid): return self._tasks[tid][0]
    def launch(self, tid, *args, **kw):
        self._stamps.append(self._clock.now()); return Future(self._tasks[tid][1](*args, **kw))
    def copy(self, src, sfid, dst, dfid):
        sa=Accessor(src,sfid); da=Accessor(dst,dfid)
        for pt in src.index_space().points(): da.write(pt, sa.read(pt))
class _SubRegion:
    def __init__(self, parent, pts): self._parent=parent; self._pts=list(pts)
    def points(self): return list(self._pts)
    def size(self): return len(self._pts)
    def read(self, fid, pt): return Accessor(self._parent,fid).read(pt)
    def write(self, fid, pt, v): Accessor(self._parent,fid).write(pt,v)
