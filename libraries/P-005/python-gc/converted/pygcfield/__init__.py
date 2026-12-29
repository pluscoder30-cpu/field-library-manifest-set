import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""python-gc CPython gc surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-005 section 11, GC part): SIL-07 dominant (64 hits) — tracked-object tables resident in the holographic address spacing: every tracked object is a resident record registered in the collector's ResidentInstanceStore, its references a ResidentArray read back on every path, and the live-identifier, root and frozen indices are ResidentArrays; SIL-02 secondary (17) — generation bookkeeping (thresholds, generation counts, per-generation stats, collection stamps) is held in a resident bookkeeping record in the same ResidentInstanceStore and read back through it on every path, with collection ordering taken from FieldClock stamps compared through the SIL-01 clock road; SIL-12 — sizes/identifiers as WaveScalars in the road form: identifiers, generations and finalizer figures are WaveScalars carried in the resident records and met by ratio in motion. Boundary, named exactly: the CPython gc module surface (Modules/gcmodule.c and its GC sources/headers, 6,075 measured lines) in field form; the rest of CPython is the boundary."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _stamp_compare
from sil02_cache_expiry import ResidentInstanceStore, collect as _store_collect
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def field_resident(values): return ResidentArray([float(v) for v in values])

class _Resident:
    """One tracked object's resident record — the unit that stands in
    the ResidentInstanceStore. Its identifier and its generation are
    WaveScalars; its finalizer figure is a WaveScalar (the full reading
    for a finalizer object, phi^-1 of it otherwise); its references are
    a ResidentArray of identifier readings; its track stamp is a
    FieldClock reading. The guest value itself stays a guest value,
    held by the record."""
    def __init__(self, oid_ws, value, refs_arr, fin_ws, gen_ws, stamp):
        self.oid=oid_ws; self.value=value; self.refs=refs_arr
        self.fin=fin_ws; self.gen=gen_ws; self.stamp=stamp

class _Bookkeeping:
    """One collector's generation bookkeeping, held as a resident
    record in the same ResidentInstanceStore: thresholds, generation
    counts and the per-generation stats rows are ResidentArrays, and
    the collection stamps stand in a ResidentArray in field-clock
    order. Every figure is read back through the store."""
    def __init__(self):
        self.thresholds=field_resident([700.0,10.0,10.0])
        self.counts=field_resident([0.0,0.0,0.0])
        self.stats=[field_resident([0.0,0.0,0.0]) for _ in range(3)]
        self.stamps=field_resident([])

class Collector:
    """The CPython gc surface over resident records.

    There is no plain dict of tracked objects, no plain threshold /
    count / stats table and no plain identifier counter beside the
    forms: tracked objects are `_Resident` records registered in
    `self._store` (a ResidentInstanceStore) and looked up through it
    on every operation; generation bookkeeping is a `_Bookkeeping`
    resident record in the same store, looked up through it on every
    read and write; the live-identifier, root and frozen indices are
    ResidentArrays re-synced on every mutation and read back on every
    path; the next-identifier counter is a WaveScalar read back at the
    point of use. The store's register/get form keys a registration by
    (key, id(obj)), so `self._adapter` and `self._bk_adapter` hold the
    record references that form needs — the adapters hold references
    only; every read and write passes through the store's register/get,
    and reclamation is the store's own form: a record dropped from its
    adapter and collected returns its registration.
    """
    def __init__(self):
        self._store=ResidentInstanceStore()
        self._adapter=[]
        self._bk_adapter=[]
        bk=_Bookkeeping(); self._store.register('pygc-bookkeeping', bk); self._bk_adapter.append(bk)
        self._oids=field_resident([]); self._roots=field_resident([]); self._frozen=field_resident([])
        self._next=WaveScalar(1.0); self._enabled=True
        self._garbage=[]; self._callbacks=[]; self._motion=1
    # -- form readings -------------------------------------------------
    def _next_step(self):
        self._motion+=1; return self._motion
    def _ratio_in_motion(self, a_ws, b_ws):
        """Resonance judgement: two WaveScalar figures meet by ratio,
        both advanced to the same step and read in motion."""
        step=self._next_step()
        wa=WaveScalar(a_ws.classical, step); wb=WaveScalar(b_ws.classical, step)
        return wa.value_in_motion()/wb.value_in_motion()
    def _bookkeeping(self):
        """The generation bookkeeping record, read back through the
        resident instance store on every path."""
        return self._store.get('pygc-bookkeeping', self._bk_adapter[0])
    def _oid_readings(self):
        return [int(WaveScalar(v).classical) for v in self._oids.to_list()]
    def _root_readings(self):
        return [int(WaveScalar(v).classical) for v in self._roots.to_list()]
    def _frozen_readings(self):
        return [int(WaveScalar(v).classical) for v in self._frozen.to_list()]
    def _sync_roots(self, root_oids):
        self._roots=field_resident([float(WaveScalar(float(o)).classical) for o in root_oids])
    def _refs_array(self, refs):
        """References enter the resident form: each identifier enters
        as a WaveScalar and its reading lands in a ResidentArray,
        held once per identifier as in the surface's reference sets."""
        out=[]
        for r in refs:
            reading=float(WaveScalar(float(r)).classical)
            if reading not in out: out.append(reading)
        return field_resident(out)
    def _resident_refs(self, oid):
        """The resident references of one tracked object, read back
        through the store: the record's own ResidentArray (SIL-07)."""
        return self._require(oid).refs
    def _ref_readings(self, oid):
        return [int(WaveScalar(v).classical) for v in self._resident_refs(oid).to_list()]
    def _lookup(self, oid):
        """Look a tracked object's record up through the resident
        instance store, the identifier matched by WaveScalar equality."""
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
        """Every live tracked record, read back through the store."""
        out=[]
        for i, reading in enumerate(self._oid_readings()):
            rec=self._store.get(reading, self._adapter[i])
            if rec is not None: out.append(rec)
        return out
    def _unregister(self, rec):
        """Reclaim one record from the store: drop it from the adapter
        and the resident indices; its store registration returns when
        the collector runs (run by the caller once its own reference
        is dropped)."""
        oid=int(rec.oid.classical)
        idx=self._oid_readings().index(oid)
        del self._adapter[idx]
        self._oids=field_resident([float(o) for o in self._oid_readings() if not WaveScalar(float(o))==rec.oid])
        self._sync_roots([r for r in self._root_readings() if not WaveScalar(float(r))==rec.oid])
    # -- enable / thresholds / counts / stats ---------------------------
    def enable(self): self._enabled=True
    def disable(self): self._enabled=False
    def isenabled(self): return self._enabled
    def set_threshold(self,t0,t1=10,t2=10):
        bk=self._bookkeeping()
        bk.thresholds=field_resident([float(WaveScalar(float(v)).classical) for v in (t0,t1,t2)])
    def get_threshold(self):
        return tuple(int(WaveScalar(v).classical) for v in self._bookkeeping().thresholds.to_list())
    def get_count(self):
        return tuple(int(WaveScalar(v).classical) for v in self._bookkeeping().counts.to_list())
    def get_stats(self):
        bk=self._bookkeeping()
        return [{"collections":int(WaveScalar(row.to_list()[0]).classical),"collected":int(WaveScalar(row.to_list()[1]).classical),"uncollectable":int(WaveScalar(row.to_list()[2]).classical)} for row in bk.stats]
    @property
    def garbage(self): return self._garbage
    @property
    def callbacks(self): return self._callbacks
    # -- tracking surface ------------------------------------------------
    def track(self,value,refs=(),root=False,finalizer=False):
        oid_ws=WaveScalar(self._next.classical)
        self._next=WaveScalar(oid_ws.classical+1.0)
        fin_ws=WaveScalar(1.0) if finalizer else WaveScalar(PHI_INV)
        rec=_Resident(oid_ws, value, self._refs_array(refs), fin_ws, WaveScalar(0.0), _CLOCK.now())
        self._store.register(int(oid_ws.classical), rec)
        self._adapter.append(rec)
        self._oids=field_resident([float(o) for o in self._oid_readings()]+[float(oid_ws.classical)])
        bk=self._bookkeeping()
        counts=[WaveScalar(v) for v in bk.counts.to_list()]
        bk.counts=field_resident([counts[0].classical+1.0, counts[1].classical, counts[2].classical])
        if root: self.add_root(int(oid_ws.classical))
        return int(oid_ws.classical)
    def untrack(self,oid):
        rec=self._lookup(oid)
        if rec is not None:
            self._unregister(rec); del rec; _store_collect()
        else:
            self._sync_roots([r for r in self._root_readings() if not WaveScalar(float(r))==WaveScalar(float(oid))])
    def is_tracked(self,oid): return self._lookup(oid) is not None
    def get(self,oid): return self._require(oid).value
    def set_ref(self,oid,other):
        rec=self._require(oid)
        rec.refs=self._refs_array(self._ref_readings(oid)+[int(WaveScalar(float(other)).classical)])
    def add_root(self,oid):
        w=WaveScalar(float(oid)); roots=self._root_readings()
        if int(w.classical) not in roots: self._sync_roots(roots+[int(w.classical)])
    def remove_root(self,oid):
        w=WaveScalar(float(oid))
        self._sync_roots([r for r in self._root_readings() if not WaveScalar(float(r))==w])
    def get_objects(self,generation=None):
        if generation is None:
            return sorted(self._oid_readings())
        target=WaveScalar(float(generation))
        return sorted(int(rec.oid.classical) for rec in self._records() if rec.gen==target)
    def get_referents(self,oid): return sorted(self._ref_readings(oid))
    # -- freeze ------------------------------------------------------------
    def freeze(self):
        self._frozen=field_resident([float(o) for o in self._oid_readings()])
    def unfreeze(self): self._frozen=field_resident([])
    def get_freeze_count(self): return int(WaveScalar(float(len(self._frozen))).classical)
    # -- collection ----------------------------------------------------------
    def _mark(self):
        """Mark phase: traverse from the root index's readings through
        the store, following each record's resident references read
        back through `_resident_refs`.

        Returns {oid reading: reach WaveScalar} — a reached object's
        reach figure is re-entered at its full identifier reading; an
        unreached object's reach figure stands at phi^-1 of its
        identifier (the waveform's other state), set in the judgement.
        """
        reach={}; stack=[WaveScalar(float(r)) for r in self._root_readings()]
        while stack:
            w=stack.pop(); oid=int(w.classical)
            if oid in reach: continue
            rec=self._lookup(oid)
            if rec is None: continue
            reach[oid]=WaveScalar(rec.oid.classical)
            stack.extend(WaveScalar(float(r)) for r in self._ref_readings(oid))
        return reach
    def _is_reached(self, rec, reach):
        """Reachability judgement, resonance form: the object's reach
        figure and its identifier figure meet by ratio in motion;
        at ratio 1 the object is reached, below 1 it is not."""
        reach_ws=reach.get(int(rec.oid.classical), WaveScalar(rec.oid.classical*PHI_INV))
        return self._ratio_in_motion(reach_ws, rec.oid)>=1.0
    def _has_finalizer(self, rec):
        """Finalizer judgement, resonance form: the record's finalizer
        figure meets the full reading by ratio in motion; at ratio 1
        the object carries a finalizer, below 1 it does not."""
        return self._ratio_in_motion(rec.fin, WaveScalar(1.0))>=1.0
    def collect(self,generation=2):
        gen=int(WaveScalar(float(generation)).classical)
        bk=self._bookkeeping()
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        # Collection ordering is taken from field-clock stamps compared
        # through the clock road: the bookkeeping stamp row stands in
        # the order those comparisons give.
        stamps=bk.stamps.to_list()+[stamp]
        bk.stamps=field_resident(sorted(stamps, key=_cmp_to_key(_stamp_compare)))
        for cb in self._callbacks: cb("start", {"generation": gen, "collected": 0, "uncollectable": 0})
        reach=self._mark()
        frozen=self._frozen_readings()
        dead=[rec for rec in self._records() if not self._is_reached(rec, reach) and int(rec.oid.classical) not in frozen]
        # The dead are worked in field-clock order: their track stamps,
        # compared through the clock road, give the collection order.
        dead.sort(key=_cmp_to_key(lambda a, b: _stamp_compare(a.stamp, b.stamp)))
        uncollectable=0; collected=0
        for rec in dead:
            if self._has_finalizer(rec): self._garbage.append(rec.value); uncollectable+=1
            else: collected+=1
        for rec in dead: self._unregister(rec)
        del dead; _store_collect()
        for rec in self._records():
            rec.gen=WaveScalar(min(2.0, rec.gen.classical+1.0))
        row=[WaveScalar(v) for v in bk.stats[gen].to_list()]
        bk.stats[gen]=field_resident([row[0].classical+1.0, row[1].classical+float(WaveScalar(float(collected)).classical), row[2].classical+float(WaveScalar(float(uncollectable)).classical)])
        bk.counts=field_resident([0.0,0.0,0.0])
        info={"generation": gen, "collected": collected, "uncollectable": uncollectable}
        for cb in self._callbacks: cb("stop", info)
        return collected
_default=Collector()
def default_collector(): return _default
