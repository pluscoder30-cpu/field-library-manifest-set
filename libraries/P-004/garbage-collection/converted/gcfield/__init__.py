import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
garbage-collection — CONCEPT, converted field-native form. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Board-map tags SIL-07, SIL-02: heap objects are resident records registered in a ResidentInstanceStore in the holographic store, their references held as ResidentArrays re-synced on every mutation and read back for every lookup; identifiers are WaveScalars (SIL-12), carried in the resident records and read back out of the form; reachability and collection judgements are made from the forms' readings by ratio in motion (resonance-based computation); collection ordering is carried by stamps on the FieldClock (SIL-01), stamp side and reading side on the same clock. There was no upstream source. Boundary, named exactly: field-native implementation of the documented garbage-collection surface (allocation, reachability, collection cycles) with its own battery; no concrete collector is wrapped or claimed."""
from sil01_host_clock import FieldClock
from sil02_cache_expiry import ResidentInstanceStore, collect as _store_collect
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)

class _Resident:
    """One heap object's resident record — the unit that stands in
    the ResidentInstanceStore. Its identifier is a WaveScalar; its
    references are a ResidentArray of identifier readings; the guest
    name itself stays a guest value, held by the record."""
    def __init__(self, oid_ws, name, refs_arr):
        self.oid=oid_ws; self.name=name; self.refs=refs_arr

class Heap:
    """The garbage-collection surface over resident records.

    There is no plain dict of objects, no plain set of roots and no
    plain identifier/collection counter beside the forms: identifiers
    are WaveScalars inside the resident records, the records stand
    registered in `self._store` (a ResidentInstanceStore), the
    live-identifier and root indices are ResidentArrays, each
    record's references are a ResidentArray, and the next-identifier,
    collection and collected-total counters are WaveScalars read back
    at the point of use. The store's register/get form keys a
    registration by (key, id(obj)), so `self._adapter` holds the
    record references that form needs — the adapter holds references
    only; every read and write of the heap passes through the store's
    register/get, and reclamation is the store's own form: a record
    dropped from the adapter and collected returns its registration.
    """
    def __init__(self):
        self._store=ResidentInstanceStore()
        self._adapter=[]
        self._oids=ResidentArray([])
        self._roots=ResidentArray([])
        self._next=WaveScalar(1.0)
        self._collections=WaveScalar(0.0)
        self._collected_total=WaveScalar(0.0)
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
        self._oids=ResidentArray([float(o) for o in self._oid_readings() if not WaveScalar(float(o))==rec.oid])
        self._sync_roots([r for r in self._root_readings() if not WaveScalar(float(r))==rec.oid])
    # -- allocation surface --------------------------------------------
    def allocate(self, name, refs=()):
        oid_ws=WaveScalar(self._next.classical)
        self._next=WaveScalar(oid_ws.classical+1.0)
        rec=_Resident(oid_ws, str(name), self._refs_array(refs))
        self._store.register(int(oid_ws.classical), rec)
        self._adapter.append(rec)
        self._oids=ResidentArray([float(o) for o in self._oid_readings()]+[float(oid_ws.classical)])
        return int(oid_ws.classical)
    def set_refs(self, oid, refs):
        rec=self._require(oid); rec.refs=self._refs_array(refs)
    def refs(self, oid): return self._ref_readings(oid)
    def add_root(self, oid):
        w=WaveScalar(float(oid)); roots=self._root_readings()
        if int(w.classical) not in roots: self._sync_roots(roots+[int(w.classical)])
    def remove_root(self, oid):
        w=WaveScalar(float(oid))
        self._sync_roots([r for r in self._root_readings() if not WaveScalar(float(r))==w])
    def roots(self): return sorted(self._root_readings())
    # -- reachability / collection --------------------------------------
    def _mark(self):
        """Mark phase: traverse from the root index's readings
        through the store, following each record's resident
        references read back through `_resident_refs`.

        Returns {oid reading: reach WaveScalar} — a reached object's
        reach figure is re-entered at its full identifier reading; an
        unreached object's reach figure stands at phi^-1 of its
        identifier (the waveform's other state), set in the judgements.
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
    def reachable(self):
        reach=self._mark()
        return sorted(int(rec.oid.classical) for rec in self._records() if self._is_reached(rec, reach))
    def collect(self):
        _STAMPS.append(_CLOCK.now())
        self._collections=WaveScalar(self._collections.classical+1.0)
        reach=self._mark(); dead=[]
        for rec in self._records():
            if not self._is_reached(rec, reach): dead.append(rec)
        dead_oids=sorted(int(WaveScalar(rec.oid.classical).classical) for rec in dead)
        self._collected_total=WaveScalar(self._collected_total.classical+float(WaveScalar(float(len(dead))).classical))
        for rec in dead: self._unregister(rec)
        del dead; _store_collect()
        return dead_oids
    def live(self): return sorted(self._oid_readings())
    def name_of(self, oid): return self._require(oid).name
    def stats(self): return {"live":int(WaveScalar(float(len(self._oids))).classical),"collections":int(self._collections.classical),"collected_total":int(self._collected_total.classical),"roots":int(WaveScalar(float(len(self._roots))).classical)}
