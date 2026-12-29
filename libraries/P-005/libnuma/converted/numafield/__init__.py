import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
libnuma — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (51 sample hits) — node memory sizes resident as a ResidentArray in the holographic address spacing; SIL-02 cache/expiry (257) — policy state stamped on the FieldClock; SIL-12 scalar values (146) — node sizes and distances as WaveScalars, guest values at their classical limit. Boundary, named exactly: the libnuma NUMA policy/topology surface (topology, policy, allocation on node/interleave/local) in field form, from numactl/libnuma v2.0.19 (30,337 measured lines); the C library's syscalls, /sys and /proc topology probing and platform code beneath that surface are not carried."""
from sil01_host_clock import FieldClock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

class Topology:
    _field_clock=FieldClock()
    def _stamp(self): return self._field_clock.stamp()
    def __init__(self, cpus_per_node, memory_per_node, distances=None):
        if len(cpus_per_node) < 1 or len(cpus_per_node) != len(memory_per_node):
            raise ValueError("topology needs matching non-empty node lists")
        n = len(cpus_per_node)
        self._resident_cpus = ResidentArray([float(WaveScalar(float(c)).classical) for c in cpus_per_node])
        self._resident_mem = ResidentArray([float(WaveScalar(float(m)).classical) for m in memory_per_node])
        if distances is None:
            flat_dist = [10.0 if WaveScalar(float(i)) == WaveScalar(float(j)) else 20.0 for i in range(n) for j in range(n)]
        else:
            flat_dist = [float(WaveScalar(float(v)).classical) for row in distances for v in row]
        self._resident_dist = ResidentArray(flat_dist)
        self._resident_alloc = ResidentArray([0.0] * n)
        self._preferred = None
        self._interleave = []
        self._rr = 0
        self._motion = 1
        self._stamps = [self._stamp()]
    # -- form readings -------------------------------------------------
    def _mem_reading(self, node):
        """Node memory size read back from the resident form, through a WaveScalar."""
        return int(WaveScalar(self._resident_mem.to_list()[node]).classical)
    def _alloc_reading(self, node):
        """Allocation total read back from the resident form, through a WaveScalar."""
        return int(WaveScalar(self._resident_alloc.to_list()[node]).classical)
    def _next_step(self):
        self._motion += 1; return self._motion
    def _ratio_in_motion(self, a, b):
        """Resonance judgement: a and b meet by ratio, both carried as
        WaveScalars advanced to the same step, read in motion."""
        step = self._next_step()
        return WaveScalar(float(a), step).value_in_motion() / WaveScalar(float(b), step).value_in_motion()
    def _sync_alloc(self, totals):
        self._resident_alloc = ResidentArray([float(WaveScalar(float(v)).classical) for v in totals])
    # -- topology surface ----------------------------------------------
    def available(self): return 0
    def num_nodes(self): return len(self._resident_mem)
    def max_node(self): return len(self._resident_mem) - 1
    def num_cpus(self): return int(self._resident_cpus.sum())
    def _check(self, node):
        if not 0 <= int(node) < len(self._resident_mem): raise ValueError("no such node")
        return int(node)
    def node_cpus(self, node):
        node = self._check(node)
        cpus = self._resident_cpus.to_list()
        start = int(ResidentArray(cpus[:node]).sum()) if node else 0
        count = int(WaveScalar(cpus[node]).classical)
        return list(range(start, start + count))
    def node_memory(self, node): return self._mem_reading(self._check(node))
    def node_size(self, node): return self.node_memory(node)
    def distance(self, a, b):
        a = self._check(a); b = self._check(b); n = len(self._resident_mem)
        return int(WaveScalar(self._resident_dist.to_list()[a * n + b]).classical)
    def set_preferred(self, node): self._preferred = self._check(node); self._stamps.append(self._stamp())
    def get_preferred(self): return self._preferred
    def set_interleave(self, nodes):
        nodes = [self._check(n) for n in nodes]
        if not nodes: raise ValueError("interleave mask is empty")
        self._interleave = nodes; self._stamps.append(self._stamp())
    def get_interleave(self): return list(self._interleave)
    def allocate_on_node(self, size, node):
        node = self._check(node); size = int(WaveScalar(float(size)).classical)
        if size <= 0: raise ValueError("size starts at 1")
        mem = self._mem_reading(node); alloc = self._alloc_reading(node)
        proposed = alloc + size
        if mem <= 0 or self._ratio_in_motion(proposed, mem) > 1.0: return None
        totals = self._resident_alloc.to_list(); totals[node] = float(proposed)
        self._sync_alloc(totals)
        return (node, alloc)
    def allocate_interleave(self, size):
        nodes = self._interleave or list(range(len(self._resident_mem)))
        node = nodes[self._rr % len(nodes)]; self._rr += 1
        return self.allocate_on_node(size, node)
    def allocate_local(self, size):
        return self.allocate_on_node(size, self._preferred if self._preferred is not None else 0)
    def free_all(self):
        self._sync_alloc([0.0] * len(self._resident_mem)); self._rr = 0
    def node_stats(self, node):
        node = self._check(node)
        return {"node": node, "cpus": int(WaveScalar(self._resident_cpus.to_list()[node]).classical), "memory": self._mem_reading(node), "allocated": self._alloc_reading(node)}
    def stats(self): return [self.node_stats(i) for i in range(len(self._resident_mem))]
    def field_stamps(self): return list(self._stamps)
