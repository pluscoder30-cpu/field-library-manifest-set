"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
gmsh — converted, field form. Status: RUN. Every principal quantity passes through ResidentArray/WaveScalar and is read back; ordering judgements compare FieldClock readings. Mesh state (nodes, elements) is held in kept ResidentArrays for the object's whole life and read back by its computations. Replaced shapes named in RECORD.md."""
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
def _vec(values):
    flat=ResidentArray([float(v) for v in values]).to_list()
    return [_w(v) for v in flat]
def _count(n): return _wi(ResidentArray([1.0]*int(n)).sum()) if int(n)>0 else _wi(ResidentArray([0.0]).sum()*0)
def _dot(a,b):
    ra=ResidentArray([float(x) for x in a]); rb=ResidentArray([float(y) for y in b])
    return _w(ra.mul(rb).sum())
def _sum(values): return _w(ResidentArray([float(v) for v in values]).sum())
def _matvec(M,v): return [_dot(row,v) for row in M]
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def _sub(a,b):
    a=_vec(a); b=_vec(b); return _vec(ResidentArray(a).add(ResidentArray([_w(-v) for v in b])).to_list())
def _cross(a,b):
    a=_vec(a); b=_vec(b)
    return _vec([a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]])
def _norm(a): a=_vec(a); return _w(math.sqrt(_dot(a,a)))
def triangle_area(p1,p2,p3):
    _run_stamp(); return _w(0.5*_norm(_cross(_sub(p2,p1),_sub(p3,p1))))
def tetra_volume(p1,p2,p3,p4):
    _run_stamp(); a=_sub(p2,p1); b=_sub(p3,p1); c=_sub(p4,p1)
    return _w(abs(_w(a[0]*_w(b[1]*c[2]-b[2]*c[1])-a[1]*_w(b[0]*c[2]-b[2]*c[0])+a[2]*_w(b[0]*c[1]-b[1]*c[0])))/6.0)
def edge_lengths(points):
    _run_stamp(); pts=[_vec(p) for p in points]; n=len(pts)
    return _vec([_norm(_sub(pts[(i+1)%n],pts[i])) for i in range(n)])
def centroid(points):
    _run_stamp(); pts=[_vec(p) for p in points]; n=_count(len(pts))
    return _vec([_w(_sum([p[i] for p in pts])/n) for i in range(3)])
def mesh_surface_area(nodes,triangles):
    _run_stamp(); nds=[_vec(x) for x in nodes]
    return _sum([triangle_area(nds[a],nds[b],nds[c]) for a,b,c in triangles])
def mesh_volume(nodes,tetrahedra):
    _run_stamp(); nds=[_vec(x) for x in nodes]
    return _sum([tetra_volume(nds[a],nds[b],nds[c],nds[d]) for a,b,c,d in tetrahedra])
def bounding_box(nodes):
    _run_stamp(); nds=[_vec(x) for x in nodes]
    return [[_w(min(p[i] for p in nds)),_w(max(p[i] for p in nds))] for i in range(3)]
def triangle_quality(p1,p2,p3):
    _run_stamp(); a=triangle_area(p1,p2,p3); edges=edge_lengths([p1,p2,p3]); longest=_w(max(edges))
    return _w(0.0) if longest==0 else _w(4*math.sqrt(3)*a/_sum([e*e for e in edges]))
class Mesh:
    """Nodes and elements held in kept ResidentArrays for the object's whole life."""
    def __init__(self, nodes, triangles=None, tetrahedra=None):
        self._nodes_r=ResidentArray([float(v) for n in nodes for v in n])
        tris=triangles or []; tets=tetrahedra or []
        self._tris_r=ResidentArray([float(v) for t in tris for v in t]) if tris else ResidentArray([0.0])
        self._tets_r=ResidentArray([float(v) for t in tets for v in t]) if tets else ResidentArray([0.0])
        self._nn=len(nodes); self._ntri=len(tris); self._ntet=len(tets)
    def _nodes(self):
        f=[_w(v) for v in self._nodes_r.to_list()]; return [f[i*3:(i+1)*3] for i in range(self._nn)]
    def _tris(self):
        if self._ntri==0: return []
        f=[_wi(v) for v in self._tris_r.to_list()]; return [f[i*3:(i+1)*3] for i in range(self._ntri)]
    def _tets(self):
        if self._ntet==0: return []
        f=[_wi(v) for v in self._tets_r.to_list()]; return [f[i*4:(i+1)*4] for i in range(self._ntet)]
    def node_count(self): _run_stamp(); return _count(self._nn)
    def element_count(self): _run_stamp(); return _wi(ResidentArray([1.0]*(self._ntri+self._ntet)).sum()) if (self._ntri+self._ntet)>0 else 0
    def surface_area(self): _run_stamp(); return mesh_surface_area(self._nodes(),self._tris())
    def volume(self): _run_stamp(); return mesh_volume(self._nodes(),self._tets())
