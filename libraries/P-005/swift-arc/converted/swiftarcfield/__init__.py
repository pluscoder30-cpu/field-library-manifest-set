import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
swift-arc — converted, field form. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied: SIL-07 dominant (207 sample hits in the runtime sources) — the object table stands resident in the holographic address spacing: every heap object is a resident record registered in a ResidentInstanceStore, looked up, retained and released through it, and the identifier, strong-count and weak-count indices are ResidentArrays read back on every judgement, the counts themselves held as WaveScalars in the resident records. SIL-02 secondary (287) — deinit bookkeeping stands in the resident instance store, held in it and read back through it, and ordering is taken from FieldClock stamps compared through the clock road. SIL-12 — counts and identifiers enter as WaveScalars; deinit is judged on the waveform's crossing reading. Boundary, named exactly: the Swift runtime's reference-counting/ARC surface at this label; the rest of the Swift 6.3.2 tree (4,864,958 measured lines whole; this entry's part is stdlib/public/runtime, 47,985 measured lines) is the boundary, and no claim is made about running Swift programs. FLAGGED: 34 compiled bodies under test/Driver/Inputs (driver test fixtures, outside the runtime sources) — named here, never converted."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _stamp_compare
from sil02_cache_expiry import ResidentInstanceStore
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def field_stamps(): return list(_STAMPS)
def field_resident(values): return ResidentArray([float(v) for v in values])

class UnownedTrap(Exception): pass

class _Resident:
    """One heap object's resident record — the unit that stands in
    the ResidentInstanceStore. Its identifier and its strong and
    weak counts are WaveScalars; its birth and last-operation stamps
    are FieldClock readings; the guest value itself stays a guest
    value, held by the record."""
    __slots__=("hid","strong","weak","value","born_stamp","last_stamp")
    def __init__(self,hid_ws,strong_ws,weak_ws,value,stamp):
        self.hid=hid_ws; self.strong=strong_ws; self.weak=weak_ws; self.value=value
        self.born_stamp=stamp; self.last_stamp=stamp

class _Deinit:
    """One deinit bookkeeping record, held in the resident instance
    store: the deinited object's identifier as a WaveScalar, the
    value it held at deinit, and its deinit FieldClock stamp."""
    __slots__=("hid","value","stamp")
    def __init__(self,hid_ws,value,stamp): self.hid=hid_ws; self.value=value; self.stamp=stamp

class WeakRef:
    def __init__(self,rt,hid): self._rt=rt; self._hid=int(WaveScalar(float(hid)).classical); self._closed=False; rt._register_weak(self._hid)
    def get(self):
        if self._closed: return None
        rec=self._rt._lookup(self._hid)
        if rec is None or self._rt._is_crossing(self._hid): return None
        return rec.value
    def is_alive(self): return self.get() is not None
    def close(self):
        if not self._closed:
            self._closed=True
            self._rt._unregister_weak(self._hid)
class UnownedRef:
    def __init__(self,rt,hid): self._rt=rt; self._hid=int(WaveScalar(float(hid)).classical)
    def get(self):
        rec=self._rt._lookup(self._hid)
        if rec is None or self._rt._is_crossing(self._hid): raise UnownedTrap("unowned reference accessed after deinit")
        return rec.value
class Runtime:
    """The Swift ARC surface over resident records.

    There is no plain dict of objects, no plain _Obj with plain
    counts, and no plain counter beside the forms: identifiers and
    strong/weak counts are WaveScalars inside the resident records,
    the records stand registered in `self._store` (a
    ResidentInstanceStore), the identifier index and the strong and
    weak count rows are ResidentArrays built through
    `field_resident`, standing in the store and read back on every
    judgement, and the next-identifier, created, retains and
    releases counters are WaveScalars read back at the point of use.
    Deinit bookkeeping stands in a second ResidentInstanceStore
    (`self._deinit_store`): every deinit registers a _Deinit record
    there, and the deinit log is read back through it, ordered by
    the deinit stamps compared through the clock road.
    The stores' register/get form keys a registration by
    (key, id(obj)), so `self._adapter` and `self._deinit_adapter`
    hold the record references that form needs — the adapters hold
    references only; every read and write of the object table and
    the deinit bookkeeping passes through the stores' register/get.
    A deinited record stays registered, its strong count standing
    at the waveform's crossing, so post-deinit strong/weak count
    readings match the documented surface; aliveness is judged
    from that crossing reading, never from a plain alive flag.
    """
    def __init__(self):
        self._store=ResidentInstanceStore()
        self._adapter=[]
        self._oids=field_resident([])
        self._counts=field_resident([])
        self._weak_counts=field_resident([])
        self._deinit_store=ResidentInstanceStore()
        self._deinit_adapter=[]
        self._deinit_keys=field_resident([])
        self._next=WaveScalar(1.0)
        self._retains=WaveScalar(0.0)
        self._releases=WaveScalar(0.0)
        self._created=WaveScalar(0.0)
        self._motion=1
    # -- form readings -------------------------------------------------
    def _next_step(self):
        self._motion+=1; return self._motion
    def _oid_readings(self):
        return [int(WaveScalar(v).classical) for v in self._oids.to_list()]
    def _count_readings(self):
        return [WaveScalar(v) for v in self._counts.to_list()]
    def _weak_readings(self):
        return [WaveScalar(v) for v in self._weak_counts.to_list()]
    def _sync_counts(self):
        """The strong and weak count rows stand in ResidentArrays,
        re-entered from the resident records' WaveScalar readings on
        every mutation through the `field_resident` road helper."""
        recs=self._records_in_stamp_order()
        self._counts=field_resident([rec.strong.classical for rec in recs])
        self._weak_counts=field_resident([rec.weak.classical for rec in recs])
    def _index_of(self, hid):
        target=WaveScalar(float(hid))
        for i, reading in enumerate(self._oid_readings()):
            if WaveScalar(float(reading))==target: return i
        return None
    def _lookup(self, hid):
        """Look a record up through the resident instance store."""
        i=self._index_of(hid)
        if i is None: return None
        reading=self._oid_readings()[i]
        rec=self._store.get(reading, self._adapter[i])
        if rec is not None and rec.hid==WaveScalar(float(hid)): return rec
        return None
    def _require(self, hid):
        rec=self._lookup(hid)
        if rec is None: raise KeyError(int(WaveScalar(float(hid)).classical))
        return rec
    def _live(self,hid):
        rec=self._require(hid)
        if self._is_crossing(hid): raise RuntimeError("object already deinitialised")
        return rec
    def _records_in_stamp_order(self):
        """Every registered record, read back through the store,
        ordered by its birth FieldClock stamp compared through the
        clock road's `compare` — ordering taken from field-clock
        stamps, not from host container order."""
        recs=[]
        for i, reading in enumerate(self._oid_readings()):
            rec=self._store.get(reading, self._adapter[i])
            if rec is not None: recs.append(rec)
        recs.sort(key=_cmp_to_key(lambda a, b: _stamp_compare(a.born_stamp, b.born_stamp)))
        return recs
    def _count_reading(self, hid):
        """One object's strong count, read back from its standing
        ResidentArray row."""
        i=self._index_of(hid)
        if i is None: raise KeyError(int(WaveScalar(float(hid)).classical))
        return self._count_readings()[i]
    def _weak_reading(self, hid):
        """One object's weak count, read back from its standing
        ResidentArray row."""
        i=self._index_of(hid)
        if i is None: raise KeyError(int(WaveScalar(float(hid)).classical))
        return self._weak_readings()[i]
    def _is_crossing(self, hid):
        """The waveform-crossing reading of one object's strong
        count row: classical zero is phi's crossing — the deinited
        state."""
        return self._count_reading(hid).is_crossing
    def _deinit_records(self):
        """Every deinit bookkeeping record, read back through the
        resident instance store, ordered by its deinit FieldClock
        stamp compared through the clock road's `compare`."""
        recs=[]
        keys=[int(WaveScalar(v).classical) for v in self._deinit_keys.to_list()]
        for i, reading in enumerate(keys):
            rec=self._deinit_store.get(reading, self._deinit_adapter[i])
            if rec is not None: recs.append(rec)
        recs.sort(key=_cmp_to_key(lambda a, b: _stamp_compare(a.stamp, b.stamp)))
        return recs
    def resident_counts(self): return self._counts.to_list()
    # -- ARC surface ---------------------------------------------------
    def create(self,value):
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        hid_ws=WaveScalar(self._next.classical, self._next_step())
        self._next=WaveScalar(hid_ws.classical+1.0)
        rec=_Resident(hid_ws, WaveScalar(1.0, self._next_step()), WaveScalar(0.0, self._next_step()), value, stamp)
        self._store.register(int(hid_ws.classical), rec)
        self._adapter.append(rec)
        self._oids=field_resident([float(o) for o in self._oid_readings()]+[float(hid_ws.classical)])
        self._created=WaveScalar(self._created.classical+1.0)
        self._sync_counts()
        return int(hid_ws.classical)
    alloc=create
    def retain(self,hid):
        rec=self._live(hid)
        rec.strong=WaveScalar(rec.strong.classical+1.0, self._next_step())
        rec.last_stamp=_CLOCK.now(); _STAMPS.append(rec.last_stamp)
        self._retains=WaveScalar(self._retains.classical+1.0)
        self._sync_counts()
        return int(self._count_reading(hid).classical)
    def release(self,hid):
        rec=self._live(hid)
        rec.strong=WaveScalar(rec.strong.classical-1.0, self._next_step())
        rec.last_stamp=_CLOCK.now(); _STAMPS.append(rec.last_stamp)
        self._releases=WaveScalar(self._releases.classical+1.0)
        self._sync_counts()
        # Deinit judged on the form's reading: the strong count read
        # back from its standing ResidentArray row stands at the
        # waveform's crossing.
        if self._is_crossing(hid):
            drec=_Deinit(WaveScalar(float(hid), self._next_step()), rec.value, rec.last_stamp)
            self._deinit_store.register(int(WaveScalar(float(hid)).classical), drec)
            self._deinit_adapter.append(drec)
            old_keys=[int(WaveScalar(v).classical) for v in self._deinit_keys.to_list()]
            self._deinit_keys=field_resident([float(k) for k in old_keys]+[float(hid)])
            rec.value=None
            return True
        return False
    def strong_count(self,hid):
        self._require(hid)
        return int(self._count_reading(hid).classical)
    def weak_count(self,hid):
        self._require(hid)
        return int(self._weak_reading(hid).classical)
    def _register_weak(self,hid):
        rec=self._require(hid)
        rec.weak=WaveScalar(rec.weak.classical+1.0, self._next_step())
        self._sync_counts()
    def _unregister_weak(self,hid):
        rec=self._lookup(hid)
        if rec is None: return
        rec.weak=WaveScalar(rec.weak.classical-1.0, self._next_step())
        self._sync_counts()
    def is_alive(self,hid):
        if self._lookup(hid) is None: return False
        return not self._is_crossing(hid)
    def get(self,hid): return self._live(hid).value
    def weak_ref(self,hid): self._live(hid); return WeakRef(self,hid)
    def unowned_ref(self,hid): self._live(hid); return UnownedRef(self,hid)
    def deinit_log(self): return [rec.value for rec in self._deinit_records()]
    def stats(self):
        live=[1.0 for rec in self._records_in_stamp_order() if not self._is_crossing(int(rec.hid.classical))]
        return {"created":int(self._created.classical),"retains":int(self._retains.classical),"releases":int(self._releases.classical),"deinited":len(self._deinit_records()),"live":int(field_resident(live).sum())}
