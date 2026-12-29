import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""boehm-gc BDWGC allocation/collection surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/boehm-gc): SIL-12 scalar values (270) — allocation sizes and object identifiers enter as WaveScalars, are carried in the resident records as WaveScalars, and are read back out of the form at every return and accounting point; the mark/sweep reclamation judgement is made from the forms' readings by ratio in motion (resonance-based computation). SIL-02 cache/expiry form (350) — reclamation bookkeeping stands in a ResidentInstanceStore: every heap object is a resident record registered in the store, looked up through the store on every operation, and reclaimed from the store (holographic address space computation). SIL-07 value arrays (65) — the live-identifier index and the root index are ResidentArrays in the holographic store, re-synced on every mutation and read back for every enumeration, and byte totals are ResidentArray sums of the resident records' size readings. SIL-04 thread/lock form (361) — collection ordering is carried by field stamps on the FieldClock, not by collector threads. No lock-free claim is made. Boundary, named exactly: the BDWGC allocation/collection surface in field form; the native collector machinery (mark/sweep threads, platform code) beneath the surface is the boundary."""
from sil01_host_clock import FieldClock
from sil02_cache_expiry import ResidentInstanceStore, collect as _store_collect
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)

class _Resident:
    """One heap object's resident record — the bookkeeping unit that
    stands in the ResidentInstanceStore. Its identifier and its size
    are WaveScalars; its references are WaveScalars; the guest value
    itself stays a guest value, held by the record."""
    def __init__(self, oid_ws, size_ws, value):
        self.oid=oid_ws; self.size=size_ws; self.value=value; self.refs=[]

class Heap:
    """The BDWGC allocation/collection surface over resident records.

    There is no plain dict of objects, no plain set of roots and no
    plain byte or identifier counter beside the forms: identifiers
    and sizes are WaveScalars inside the resident records, the
    records stand registered in `self._store` (a
    ResidentInstanceStore), the live-identifier and root indices are
    ResidentArrays, and the next-identifier and collection counters
    are WaveScalars read back at the point of use. The store's
    register/get form keys a registration by (key, id(obj)), so
    `self._adapter` holds the record references that form needs —
    the adapter holds references only; every read and write of the
    bookkeeping passes through the store's register/get, and
    reclamation is the store's own: a record dropped from the
    adapter and collected returns its registration.
    """
    def __init__(self):
        self._store=ResidentInstanceStore()
        self._adapter=[]
        self._oids=ResidentArray([])
        self._roots=ResidentArray([])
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
    def _sync_roots(self, root_oids):
        self._roots=ResidentArray([float(WaveScalar(float(o)).classical) for o in root_oids])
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
    def allocate(self, value, size=16):
        size_ws=WaveScalar(float(size))
        oid_ws=WaveScalar(self._next.classical)
        self._next=WaveScalar(oid_ws.classical+1.0)
        rec=_Resident(oid_ws, size_ws, value)
        self._store.register(int(oid_ws.classical), rec)
        self._adapter.append(rec)
        self._oids=ResidentArray([float(o) for o in self._oid_readings()]+[float(oid_ws.classical)])
        return int(oid_ws.classical)
    allocate_atomic=allocate
    malloc=allocate
    def get(self, oid):
        return self._require(oid).value
    def set_ref(self, oid, other):
        rec=self._require(oid); rec.refs.append(WaveScalar(float(other)))
    def add_root(self, oid):
        w=WaveScalar(float(oid)); roots=self._root_readings()
        if int(w.classical) not in roots: self._sync_roots(roots+[int(w.classical)])
    def remove_root(self, oid):
        w=WaveScalar(float(oid))
        self._sync_roots([r for r in self._root_readings() if not WaveScalar(float(r))==w])
    def is_root(self, oid):
        w=WaveScalar(float(oid))
        return any(WaveScalar(float(r))==w for r in self._root_readings())
    def free(self, oid):
        rec=self._require(oid)
        self._unregister(rec)
        del rec; _store_collect()
    def live_count(self):
        return int(WaveScalar(float(len(self._oids))).classical)
    def bytes_allocated(self):
        sizes=[rec.size.classical for rec in self._records()]
        return int(ResidentArray(sizes).sum())
    def collections(self):
        return int(self._collections.classical)
    def _mark(self):
        """Mark phase: traverse from the roots through the store.

        Returns {oid reading: reach WaveScalar} — a reached object's
        reach figure is re-entered at its full size reading; an
        unreached object's reach figure stands at phi^-1 of its size
        (the waveform's other state), set in collect's judgement.
        """
        reach={}; stack=[WaveScalar(float(r)) for r in self._root_readings()]
        while stack:
            w=stack.pop(); oid=int(w.classical)
            if oid in reach: continue
            rec=self._lookup(oid)
            if rec is None: continue
            reach[oid]=WaveScalar(rec.size.classical)
            stack.extend(rec.refs)
        return reach
    def collect(self):
        _STAMPS.append(_CLOCK.now())
        self._collections=WaveScalar(self._collections.classical+1.0)
        reach=self._mark(); dead=[]
        for rec in self._records():
            size_ws=rec.size
            reach_ws=reach.get(int(rec.oid.classical), WaveScalar(size_ws.classical*PHI_INV))
            # Reclaim judgement, resonance form: the reach figure and
            # the size figure meet by ratio in motion; below ratio 1
            # the object is unreachable and is reclaimed.
            if self._ratio_in_motion(reach_ws, size_ws)<1.0: dead.append(rec)
        n=int(WaveScalar(float(len(dead))).classical)
        for rec in dead: self._unregister(rec)
        del dead; _store_collect()
        return n
    def reachable(self, oid):
        target=WaveScalar(float(oid)); reach=self._mark()
        if int(target.classical) not in reach: return False
        rec=self._lookup(int(target.classical))
        if rec is None: return False
        # Judged from the forms' readings by ratio in motion: a
        # reached object's reach figure stands at ratio 1 to its size.
        return self._ratio_in_motion(reach[int(target.classical)], rec.size)>=1.0
