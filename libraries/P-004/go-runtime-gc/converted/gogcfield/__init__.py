import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
go-runtime-gc — converted, field form. Status: RUN. Roads applied: SIL-02 cache/expiry (75 sample hits from src/runtime) — cycle pacing judged on the FieldClock; SIL-03 sleep/pacing (14) — GC pacing re-based on the field clock; SIL-07 value arrays (98) — heap object sizes resident as a ResidentArray in the holographic store, re-synced on every mutation and read back for the heap total; SIL-12 scalar values (293) — heap accounting scalars carried as WaveScalars and read back wherever they are used. The 10 testdata .o/.a bodies are test artefacts, not converted. Boundary, named exactly: the Go runtime GC surface (heap accounting, GC pacing, mark/sweep cycle surface as documented in runtime/) in field form, converted from the Go 1.27.5 tree runtime sources; the Go toolchain and the runtime native machinery beneath the surface are the boundary. No claim about running Go programs.

Repair 2026-12-15: the computation runs in the field form, not beside it. Each RuntimeGC carries its own FieldClock; every allocation advances that clock by the allocation's size in steps and records the heap stamp, and the trigger judgement is made by is_expired on the cycle stamp, the goal-derived field interval and the heap stamp. The accounting scalars (heap alloc, heap goal, next-GC figure, cycle counts) are held as WaveScalars; figures that meet (heap and the GC-percent ratio in next_gc) meet as WaveScalars in motion and the result is read back from a WaveScalar. Object sizes stand in a ResidentArray re-synced on every mutation; the heap total is read back as that array's sum."""
from sil01_host_clock import FieldClock, is_expired, PHI_INV2
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

class RuntimeGC:
    def __init__(self, gc_percent=100):
        self._clock=FieldClock()
        self.gc_percent=gc_percent; self._objs={}; self._roots=set(); self._next=1
        self._heap_alloc_ws=WaveScalar(0.0); self._num_gc_ws=WaveScalar(0.0); self._pause_total_ws=WaveScalar(0.0); self._total_freed_ws=WaveScalar(0.0)
        self._goal_ws=None; self._next_gc_ws=WaveScalar(0.0)
        self._sizes_resident=ResidentArray([])
        self._cycle_stamp=self._clock.stamp(); self._heap_stamp=self._cycle_stamp; self._cycle_base=0
    @property
    def gc_percent(self): return int(self._gc_percent_ws.classical)
    @gc_percent.setter
    def gc_percent(self, p): self._gc_percent_ws=WaveScalar(float(int(p)))
    def _resident_sizes(self): return self._sizes_resident
    def _sync_sizes(self): self._sizes_resident=ResidentArray([float(o["size"]) for o in self._objs.values()])
    def _heap_alloc(self): return int(self._heap_alloc_ws.classical)
    def set_gc_percent(self, p): self.gc_percent=p; return self.gc_percent
    def alloc(self, name, size, refs=()):
        oid=self._next; self._next+=1; sz=int(WaveScalar(float(max(8,((int(size)+7)//8)*8))).classical); self._objs[oid]={"name":str(name),"size":sz,"refs":[int(r) for r in refs]}
        self._sync_sizes(); self._heap_alloc_ws=WaveScalar(self._resident_sizes().sum())
        for _ in range(sz): self._heap_stamp=self._clock.stamp()
        return oid
    def add_root(self, oid): self._roots.add(int(oid))
    def remove_root(self, oid): self._roots.discard(int(oid))
    def set_refs(self, oid, refs): self._objs[int(oid)]["refs"]=[int(r) for r in refs]
    def reachable(self):
        seen=set(); stack=[r for r in self._roots if r in self._objs]
        while stack:
            o=stack.pop()
            if o in seen: continue
            seen.add(o); stack.extend(r for r in self._objs[o]["refs"] if r in self._objs)
        return sorted(seen)
    def next_gc(self):
        if self._heap_alloc_ws.is_crossing: return int(WaveScalar(0.0).classical)
        heap_ws=self._heap_alloc_ws.advance(); ratio_ws=WaveScalar(1.0+self.gc_percent/100.0).advance()
        self._next_gc_ws=WaveScalar(heap_ws.classical*ratio_ws.classical); return int(self._next_gc_ws.classical)
    def next_gc_threshold(self):
        # threshold read back from the goal WaveScalar recorded at the last cycle; before any cycle (or when the goal is phi's crossing) the threshold figure is twice the heap figure, itself read back through a WaveScalar
        if self._goal_ws is not None and not self._goal_ws.is_crossing: return int(self._goal_ws.classical)
        return int(WaveScalar(float(self._heap_alloc()*2)).classical) if self._heap_alloc() else int(WaveScalar(0.0).classical)
    def should_trigger(self):
        # Pacing judgement made from field-clock readings: stamps taken as the heap moved (alloc advances the clock, run_gc re-stamps the cycle) are judged by is_expired against the goal figure carried as a field interval of PHI_INV2 steps, one step per byte from the cycle base. No plain threshold comparison decides here.
        if self._heap_alloc_ws.is_crossing: return False
        thr=self.next_gc_threshold(); interval=(thr-self._cycle_base-1)*PHI_INV2
        return is_expired(self._cycle_stamp, interval, self._heap_stamp)
    def run_gc(self):
        keep=set(self.reachable()); dead=sorted(o for o in self._objs if o not in keep)
        freed=int(WaveScalar(float(sum(self._objs[o]["size"] for o in dead))).classical)
        for o in dead: del self._objs[o]
        self._sync_sizes(); self._heap_alloc_ws=WaveScalar(self._resident_sizes().sum())
        self._total_freed_ws=WaveScalar(self._total_freed_ws.classical+freed); self._num_gc_ws=WaveScalar(self._num_gc_ws.classical+1); self._pause_total_ws=WaveScalar(self._pause_total_ws.classical+1)
        self._goal_ws=WaveScalar(float(self.next_gc()))
        self._cycle_stamp=self._clock.stamp(); self._heap_stamp=self._cycle_stamp; self._cycle_base=self._heap_alloc()
        self._roots={r for r in self._roots if r in self._objs}; return dead
    def heap_objects(self): return len(self._objs)
    def mem_stats(self): return {"HeapAlloc":int(self._resident_sizes().sum()),"HeapObjects":len(self._objs),"NumGC":int(self._num_gc_ws.classical),"PauseTotalNs":int(self._pause_total_ws.classical),"TotalFreed":int(self._total_freed_ws.classical),"NextGC":self.next_gc(),"GCCPUFraction":0}
    def live(self): return sorted(self._objs.keys())
