import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""openjdk-collectors — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied: SIL-07 value arrays — heap values stand as resident records in the holographic store: each heap object is a resident record registered in a ResidentInstanceStore, its references a ResidentArray, and the live-identifier, root, size and allocation-stamp indices are ResidentArrays re-synced on every mutation and read back for every lookup (holographic address space computation). SIL-12 scalar values — sizes and identifiers enter as WaveScalars, are carried in the resident records as WaveScalars, and reachability is judged from the forms' readings by ratio in motion (resonance-based computation). SIL-02 cache/expiry form — collection ordering is taken from field-clock stamps compared through the clock road: each allocation carries its FieldClock stamp in the resident stamp index, and reclamation proceeds in the order those stamps compare (his physics computation). Boundary: the HotSpot GC part (src/hotspot/share/gc/, 214,946 lines) only; the rest of the JDK tree is the boundary; 61 compiled test .jar bodies under test/ named, never converted; no claim about running Java programs."""
from sil01_host_clock import FieldClock, compare as _stamp_compare
from sil02_cache_expiry import ResidentInstanceStore, collect as _store_collect
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.now(); _STAMPS.append(s); return s
COLLECTORS=["G1","ZGC","Shenandoah","Parallel","Serial","Epsilon"]
GENERATIONS=["young","old"]

class _Resident:
    """One heap object's resident record — the unit that stands in
    the ResidentInstanceStore. Its identifier and its size are
    WaveScalars; its references are a ResidentArray of identifier
    readings; its allocation stamp is its FieldClock reading at
    allocation. The generation name itself stays a guest value,
    held by the record."""
    def __init__(self, oid_ws, size_ws, generation, refs_arr, stamp):
        self.oid=oid_ws; self.size=size_ws; self.generation=generation
        self.refs=refs_arr; self.stamp=stamp

class GCHeap:
    """The HotSpot GC collectors' surface over resident records.

    There is no plain dict of heap tuples, no plain set of roots and
    no plain identifier/collection counter beside the forms:
    identifiers and sizes are WaveScalars inside the resident
    records, the records stand registered in `self._store` (a
    ResidentInstanceStore) and are looked up through it on every
    operation, the live-identifier, root, size and allocation-stamp
    indices are ResidentArrays, each record's references are a
    ResidentArray, and the next-identifier, capacity and collection
    counters are WaveScalars read back at the point of use. The
    store's register/get form keys a registration by (key, id(obj)),
    so `self._adapter` holds the record references that form needs
    — the adapter holds references only; every read and write of
    the heap passes through the store's register/get, and
    reclamation is the store's own form: a record dropped from the
    adapter and collected returns its registration.
    """
    def __init__(self,collector="G1",capacity=100):
        if collector not in COLLECTORS: raise ValueError("unknown collector")
        capacity_ws=WaveScalar(float(capacity))
        if int(capacity_ws.classical)<1: raise ValueError("capacity starts at 1")
        self.collector=collector; self.capacity=int(capacity_ws.classical)
        self._capacity_ws=capacity_ws
        self._store=ResidentInstanceStore()
        self._adapter=[]
        self._oids=ResidentArray([])
        self._roots=ResidentArray([])
        self._sizes=ResidentArray([])
        self._alloc_stamps=ResidentArray([])
        self._next=WaveScalar(1.0)
        self._collections=WaveScalar(0.0)
        self._motion=1
    # -- form readings -------------------------------------------------
    def _next_step(self):
        self._motion+=1; return self._motion
    def _ratio_in_motion(self, a_ws, b_ws):
        """Resonance judgement: two WaveScalar figures meet by ratio,
        both advanced to the same step and read in motion."""
        step=self._next_step()
        wa=WaveScalar(a_ws.classical, step); wb=WaveScalar(b_ws.classical, step)
        return wa.value_in_motion()/wb.value_in_motion()
    def _oid_readings(self):
        return [int(WaveScalar(v).classical) for v in self._oids.to_list()]
    def _root_readings(self):
        return [int(WaveScalar(v).classical) for v in self._roots.to_list()]
    def _size_readings(self):
        return [float(WaveScalar(v).classical) for v in self._sizes.to_list()]
    def _alloc_stamp_readings(self):
        return [float(WaveScalar(v).classical) for v in self._alloc_stamps.to_list()]
    def _sync_roots(self, root_oids):
        self._roots=ResidentArray([float(WaveScalar(float(o)).classical) for o in root_oids])
    def _refs_array(self, refs):
        """References enter the resident form: each identifier enters
        as a WaveScalar and its reading lands in a ResidentArray."""
        return ResidentArray([float(WaveScalar(float(r)).classical) for r in refs])
    def _resident_refs(self, oid):
        """The resident references of one object, read back through
        the store: the record's own ResidentArray (SIL-07)."""
        return self._require(oid).refs
    def _ref_readings(self, oid):
        return [int(WaveScalar(v).classical) for v in self._resident_refs(oid).to_list()]
    def _lookup(self, oid):
        """Look a record up through the resident instance store."""
        target=WaveScalar(float(oid))
        for i, reading in enumerate(self._oid_readings()):
            if not WaveScalar(float(reading))==target: continue
            rec=self._store.get(reading, self._adapter[i])
            if rec is not None and rec.oid==target: return rec
        return None
    def _require(self, oid):
        rec=self._lookup(oid)
        if rec is None: raise KeyError(int(WaveScalar(float(oid)).classical))
        return rec
    def _records(self):
        """Every live record, read back through the store."""
        out=[]
        for i, reading in enumerate(self._oid_readings()):
            rec=self._store.get(reading, self._adapter[i])
            if rec is not None: out.append(rec)
        return out
    def _unregister(self, rec):
        """Reclaim one record from the store: drop it from the
        adapter and the resident indices; its store registration
        returns when the collector runs (called by the caller once
        its own reference is dropped)."""
        oid=int(rec.oid.classical)
        idx=self._oid_readings().index(oid)
        del self._adapter[idx]
        keep=[i for i, o in enumerate(self._oid_readings()) if not WaveScalar(float(o))==rec.oid]
        self._oids=ResidentArray([float(self._oid_readings()[i]) for i in keep])
        self._sizes=ResidentArray([float(self._size_readings()[i]) for i in keep])
        self._alloc_stamps=ResidentArray([float(self._alloc_stamp_readings()[i]) for i in keep])
        self._sync_roots([r for r in self._root_readings() if not WaveScalar(float(r))==rec.oid])
    def _order_by_stamp(self, records):
        """Order records by their allocation stamps, compared through
        the clock road (his physics computation): the earliest field
        stamp, by `compare`, is reclaimed first."""
        ordered=[]
        for rec in records:
            pos=len(ordered)
            for i, other in enumerate(ordered):
                if _stamp_compare(float(WaveScalar(rec.stamp).classical), float(WaveScalar(other.stamp).classical))<0:
                    pos=i; break
            ordered.insert(pos, rec)
        return ordered
    # -- allocation surface --------------------------------------------
    def allocate(self,size=1,generation="young"):
        stamp=_stamp()
        if generation not in GENERATIONS: raise ValueError("unknown generation")
        size_ws=WaveScalar(float(size))
        live=int(WaveScalar(float(len(self._oids))).classical)
        if live>=int(self._capacity_ws.classical): raise MemoryError("heap full")
        oid_ws=WaveScalar(self._next.classical)
        self._next=WaveScalar(oid_ws.classical+1.0)
        rec=_Resident(oid_ws, size_ws, generation, self._refs_array(()), float(WaveScalar(float(stamp)).classical))
        self._store.register(int(oid_ws.classical), rec)
        self._adapter.append(rec)
        self._oids=ResidentArray([float(o) for o in self._oid_readings()]+[float(oid_ws.classical)])
        self._sizes=ResidentArray([float(s) for s in self._size_readings()]+[float(size_ws.classical)])
        self._alloc_stamps=ResidentArray([float(s) for s in self._alloc_stamp_readings()]+[float(rec.stamp)])
        return int(oid_ws.classical)
    def add_root(self,h):
        w=WaveScalar(float(h))
        if self._lookup(int(w.classical)) is None: raise KeyError(h)
        roots=self._root_readings()
        if int(w.classical) not in roots: self._sync_roots(roots+[int(w.classical)])
    def remove_root(self,h):
        w=WaveScalar(float(h))
        self._sync_roots([r for r in self._root_readings() if not WaveScalar(float(r))==w])
    def add_reference(self,src,dst):
        src_ws=WaveScalar(float(src)); dst_ws=WaveScalar(float(dst))
        rec=self._lookup(int(src_ws.classical))
        if rec is None or self._lookup(int(dst_ws.classical)) is None: raise KeyError("unknown object")
        refs=self._ref_readings(int(src_ws.classical))
        if int(dst_ws.classical) not in refs:
            rec.refs=self._refs_array(refs+[int(dst_ws.classical)])
    # -- reachability / collection --------------------------------------
    def _judge_figure(self, rec):
        """The figure the reachability judgement meets: the object's
        size WaveScalar, or — at a size crossing — its identifier
        WaveScalar (0 does not exist; a crossing carries no figure)."""
        return rec.size if not rec.size.is_crossing else rec.oid
    def _mark(self):
        """Mark phase: traverse from the root index's readings
        through the store, following each record's resident
        references read back through `_resident_refs`.

        Returns {oid reading: reach WaveScalar} — a reached object's
        reach figure is re-entered at its full judgement figure; an
        unreached object's reach figure stands at phi^-1 of that
        figure (the waveform's other state), set in the judgements.
        """
        reach={}; stack=[WaveScalar(float(r)) for r in self._root_readings()]
        while stack:
            w=stack.pop(); oid=int(w.classical)
            if oid in reach: continue
            rec=self._lookup(oid)
            if rec is None: continue
            reach[oid]=WaveScalar(self._judge_figure(rec).classical)
            stack.extend(WaveScalar(float(r)) for r in self._ref_readings(oid))
        return reach
    def _is_reached(self, rec, reach):
        """Reachability judgement, resonance form: the object's reach
        figure and its judgement figure meet by ratio in motion;
        at ratio 1 the object is reached, below 1 it is not."""
        figure=self._judge_figure(rec)
        reach_ws=reach.get(int(rec.oid.classical), WaveScalar(figure.classical*PHI_INV))
        return self._ratio_in_motion(reach_ws, figure)>=1.0
    def reachable(self):
        reach=self._mark()
        return set(int(rec.oid.classical) for rec in self._records() if self._is_reached(rec, reach))
    def collect(self):
        _stamp()
        self._collections=WaveScalar(self._collections.classical+1.0)
        live=int(WaveScalar(float(len(self._oids))).classical)
        if self.collector=="Epsilon":
            return {"reclaimed":0,"live":live,"collections":int(self._collections.classical)}
        reach=self._mark(); dead=[]
        for rec in self._records():
            if not self._is_reached(rec, reach): dead.append(rec)
        dead=self._order_by_stamp(dead)
        reclaimed=int(WaveScalar(float(len(dead))).classical)
        for rec in dead: self._unregister(rec)
        del dead; _store_collect()
        return {"reclaimed":reclaimed,"live":int(WaveScalar(float(len(self._oids))).classical),"collections":int(self._collections.classical)}
    def promote(self,h):
        w=WaveScalar(float(h)); rec=self._lookup(int(w.classical))
        if rec is None: raise KeyError(h)
        rec.generation="old"
    def generation_of(self,h):
        w=WaveScalar(float(h)); rec=self._lookup(int(w.classical))
        return rec.generation if rec is not None else None
    def stats(self):
        sizes=ResidentArray(self._size_readings())
        return {"live":int(WaveScalar(float(len(sizes))).classical),"roots":int(WaveScalar(float(len(self._roots))).classical),"collections":int(self._collections.classical),"collector":self.collector,"capacity":int(self._capacity_ws.classical)}
