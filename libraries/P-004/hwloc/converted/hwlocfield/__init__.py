import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""hwloc topology surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/hwloc): SIL-07 value arrays (64 sample hits) — the topology object table IS one flat ResidentArray in the holographic store (holographic address space computation): built at topology construction, re-synced on every mutation, and read back for every query; there is no plain list of dicts. Each resident row carries, in order: the type code (the resident index of the type name in the documented type table, codes starting at 1), logical index, OS index, cpuset value, memory in KB, cache size in KB, and the parent row code (the parent row's position plus 1; the crossing value stands where an object has no parent). SIL-12 scalar values (81) — indices, sizes and distances enter as WaveScalars and are read back out of the form; distance and depth judgements are made from the forms' readings, figures meeting by ratio in motion (resonance-based computation). SIL-04 thread/lock form (112) — object ordering is carried by field stamps on the field clock, held in a resident stamp table, read back and compared where object order is returned. SIL-02 cache/resident form (631) — topology objects held in the resident instance store form. Boundary, named exactly: the hwloc topology surface (machine/NUMA/cache/core topology discovery and binding surface as documented) in field form; the OS discovery backends beneath the surface are the boundary — no claim that real hardware is probed on this desk; the topology the surface carries is the documented form."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

_TYPES=["Machine","Package","NUMANode","L3Cache","L2Cache","L1Cache","Core","PU"]
_DEPTH={"Machine":0,"Package":1,"NUMANode":1,"L3Cache":2,"L2Cache":3,"L1Cache":4,"Core":5,"PU":6}
_CACHE_TYPES=("L3Cache","L2Cache","L1Cache")
_ROW=7  # resident row width: type code, logical, os, cpuset, memory_kb, cache_kb, parent code
_DEPTH_RES=ResidentArray([float(_DEPTH[t]) for t in _TYPES])
_CLOCK=FieldClock()
_DISPATCH_STAMPS=ResidentArray([_CLOCK.stamp()])
def dispatch_stamps(): return [float(s) for s in _DISPATCH_STAMPS.to_list()]
def _note_dispatch():
    global _DISPATCH_STAMPS
    _DISPATCH_STAMPS=ResidentArray([float(s) for s in _DISPATCH_STAMPS.to_list()]+[float(_CLOCK.stamp())])

def _type_code(obj_type):
    """The resident index of a type name: its position in the documented
    type table, carried as a WaveScalar and read back (codes start at 1)."""
    if obj_type not in _TYPES: raise KeyError(obj_type)
    return int(WaveScalar(float(_TYPES.index(obj_type)+1)).classical)

class Topology:
    """The hwloc topology surface in its documented form: a tree of
    objects (Machine, Package, NUMANode, caches, Core, PU), each with a
    type, a logical index, an OS index and a cpuset; NUMA nodes carry
    local memory; NUMA distances are carried as a distance matrix. The
    object table is a ResidentArray in the holographic store; every
    query reads the table back from the resident form."""
    _field_clock=FieldClock()
    def _stamp(self): return self._field_clock.stamp()
    def _resident(self): return self._table
    def __init__(self, packages=1, numa_nodes=2, cores_per_node=2, threads_per_core=2, memory_kb_per_node=8388608):
        numa_ws=WaveScalar(float(numa_nodes)); cores_ws=WaveScalar(float(cores_per_node)); threads_ws=WaveScalar(float(threads_per_core))
        if int(numa_ws.classical)<1 or int(cores_ws.classical)<1 or int(threads_ws.classical)<1: raise ValueError("topology dimensions start at 1")
        self._mem_ws=WaveScalar(float(memory_kb_per_node)); self._numa_ws=numa_ws; self._motion=1
        self._table=ResidentArray([]); self._stamps=ResidentArray([]); self._distances=ResidentArray([])
        total_cores=int(ResidentArray([float(int(cores_ws.classical))]*int(numa_ws.classical)).sum())
        total_pus=int(ResidentArray([float(int(threads_ws.classical))]*total_cores).sum())
        def cpuset(first, count):
            bits=ResidentArray([float(1<<i) for i in range(int(WaveScalar(float(first)).classical), int(WaveScalar(float(first)).classical)+int(WaveScalar(float(count)).classical))])
            return int(WaveScalar(bits.sum()).classical)
        machine_total=int(ResidentArray([float(self._mem_ws.classical)]*int(numa_ws.classical)).sum())
        machine_code=self._append("Machine",0,0,cpuset(0,total_pus),machine_total,0,0)
        package_code=machine_code
        for p in range(int(WaveScalar(float(packages)).classical)):
            package_code=self._append("Package",p,p,cpuset(0,total_pus),0,0,machine_code)
        pu=0
        for n in range(int(numa_ws.classical)):
            node_cpus=int(cores_ws.classical)*int(threads_ws.classical)
            node_code=self._append("NUMANode",n,n,cpuset(pu,node_cpus),int(self._mem_ws.classical),0,package_code)
            l3_code=self._append("L3Cache",n,n,cpuset(pu,node_cpus),0,16384,node_code)
            for c in range(int(cores_ws.classical)):
                core_first=int(ResidentArray([float(pu),float(c*int(threads_ws.classical))]).sum())
                row_logical=n*int(cores_ws.classical)+c
                l2_code=self._append("L2Cache",row_logical,row_logical,cpuset(core_first,int(threads_ws.classical)),0,256,l3_code)
                l1_code=self._append("L1Cache",row_logical,row_logical,cpuset(core_first,int(threads_ws.classical)),0,32,l2_code)
                core_code=self._append("Core",row_logical,row_logical,cpuset(core_first,int(threads_ws.classical)),0,0,l1_code)
                for t in range(int(threads_ws.classical)):
                    self._append("PU",core_first+t,core_first+t,cpuset(core_first+t,1),0,0,core_code)
            pu=int(ResidentArray([float(pu),float(node_cpus)]).sum())
        self._sync_distances(); _note_dispatch()
    # -- form readings -------------------------------------------------
    def _read_rows(self):
        """Decode the resident table's read-back into transient row tuples
        (type code, logical index, OS index, cpuset value, memory_kb,
        cache_kb, parent code); every numeric field is read out through
        a WaveScalar at this point."""
        vals=self._resident().to_list(); rows=[]
        for k in range(0,len(vals),_ROW):
            rows.append(tuple(int(WaveScalar(vals[k+j]).classical) for j in range(_ROW)))
        return rows
    def _read_stamps(self): return [float(s) for s in self._stamps.to_list()]
    def _sync(self, rows, stamps):
        flat=[]
        for row in rows: flat.extend(float(WaveScalar(float(v)).classical) for v in row)
        self._table=ResidentArray(flat)
        self._stamps=ResidentArray([float(s) for s in stamps])
    def _append(self, obj_type, logical_index, os_index, cpuset_value, memory_kb, cache_kb, parent_code):
        rows=self._read_rows(); stamps=self._read_stamps()
        rows.append((_type_code(obj_type), int(WaveScalar(float(logical_index)).classical), int(WaveScalar(float(os_index)).classical), int(WaveScalar(float(cpuset_value)).classical), int(WaveScalar(float(memory_kb)).classical), int(WaveScalar(float(cache_kb)).classical), int(WaveScalar(float(parent_code)).classical)))
        stamps.append(self._stamp()); self._sync(rows, stamps)
        return len(rows)  # this row's code: its position plus 1 stands in children's parent field as len(rows) here
    def _sync_distances(self):
        n=int(self._numa_ws.classical); flat=[]
        for i in range(n):
            for j in range(n):
                flat.append(float(WaveScalar(10.0 if WaveScalar(float(i))==WaveScalar(float(j)) else 21.0).classical))
        self._distances=ResidentArray(flat)
    def _next_step(self):
        self._motion+=1; return self._motion
    def _ratio_in_motion(self, a, b):
        """Resonance judgement: a and b meet by ratio, both carried as
        WaveScalars advanced to the same step, read in motion."""
        step=self._next_step()
        return WaveScalar(float(a),step).value_in_motion()/WaveScalar(float(b),step).value_in_motion()
    def _decode(self, row):
        name=_TYPES[int(WaveScalar(float(row[0])).classical)-1]
        obj={"type":name,"logical_index":int(WaveScalar(float(row[1])).classical),"os_index":int(WaveScalar(float(row[2])).classical),"cpuset":"0x%02x" % int(WaveScalar(float(row[3])).classical),"memory_kb":int(WaveScalar(float(row[4])).classical)}
        if name in _CACHE_TYPES: obj["cache_kb"]=int(WaveScalar(float(row[5])).classical)
        return obj
    def _ordered_rows(self):
        """Rows in field-stamp order: the stamps are read back from the
        resident stamp table and compared with the field clock's compare
        where the returned order is judged."""
        pairs=list(zip(self._read_rows(), self._read_stamps()))
        pairs.sort(key=_cmp_to_key(lambda a,b: _clock_compare(a[1],b[1])))
        return [row for row,_stamp_value in pairs]
    def _find_row(self, obj_type, logical_index):
        code=_type_code(obj_type); target=WaveScalar(float(logical_index))
        for pos,row in enumerate(self._read_rows()):
            if int(WaveScalar(float(row[0])).classical)==code and WaveScalar(float(row[1]))==target: return pos,row
        return None,None
    # -- topology surface ----------------------------------------------
    def depth_of(self, obj_type):
        code=_type_code(obj_type)
        return int(WaveScalar(_DEPTH_RES.to_list()[code-1]).classical)
    def types(self): return list(_TYPES)
    def objects(self, obj_type=None):
        code=_type_code(obj_type) if obj_type is not None else None
        return [self._decode(row) for row in self._ordered_rows() if code is None or int(WaveScalar(float(row[0])).classical)==code]
    def count(self, obj_type):
        code=_type_code(obj_type)
        matches=[1.0 for row in self._read_rows() if int(WaveScalar(float(row[0])).classical)==code]
        return int(WaveScalar(ResidentArray(matches).sum()).classical)
    def get_obj(self, obj_type, logical_index=0):
        _pos,row=self._find_row(obj_type, logical_index)
        return self._decode(row) if row is not None else None
    def parent_of(self, obj_type, logical_index=0):
        _pos,row=self._find_row(obj_type, logical_index)
        if row is None: return None
        parent_code=int(WaveScalar(float(row[6])).classical)
        if WaveScalar(float(parent_code)).is_crossing: return None
        return self._decode(self._read_rows()[parent_code-1])
    def children_of(self, obj_type, logical_index=0):
        pos,_row=self._find_row(obj_type, logical_index)
        if pos is None: return []
        own_code=pos+1
        return [self._decode(row) for row in self._ordered_rows() if int(WaveScalar(float(row[6])).classical)==own_code]
    def whole_cpuset(self): return self.get_obj("Machine",0)["cpuset"]
    def memory_of(self, numa_index):
        o=self.get_obj("NUMANode",numa_index); return int(WaveScalar(float(o["memory_kb"])).classical) if o else None
    def total_memory_kb(self): return int(WaveScalar(float(self.get_obj("Machine",0)["memory_kb"])).classical)
    def distance(self, a, b):
        ai=int(WaveScalar(float(a)).classical); bi=int(WaveScalar(float(b)).classical); n=int(self._numa_ws.classical)
        if ai<0 or bi<0: return None
        if self._ratio_in_motion(ai,n)>=1.0 or self._ratio_in_motion(bi,n)>=1.0: return None
        cell=int(ResidentArray([float(ai*n),float(bi)]).sum())
        return int(WaveScalar(self._distances.to_list()[cell]).classical)
    def distance_matrix(self):
        n=int(self._numa_ws.classical)
        return [[self.distance(i,j) for j in range(n)] for i in range(n)]
    def is_in_cpuset(self, obj_type, logical_index, pu):
        o=self.get_obj(obj_type,logical_index)
        if o is None: return False
        cpuset_value=int(WaveScalar(float(int(o["cpuset"],16))).classical); pu_read=int(WaveScalar(float(pu)).classical)
        return bool(cpuset_value & (1<<pu_read))
VERSION="2.16.0"
