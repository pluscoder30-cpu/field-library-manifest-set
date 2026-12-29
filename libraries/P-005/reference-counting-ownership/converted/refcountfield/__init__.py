import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""reference-counting-ownership — converted, field form, field-native. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied: SIL-07 dominant — the ownership table stands resident in the holographic address spacing: every owned object is a resident record registered in a ResidentInstanceStore, looked up and released through it, and the identifier and count indices are ResidentArrays read back on every judgement, the counts themselves held as WaveScalars in the resident records. SIL-02 secondary — liveness bookkeeping stands in the resident instance store, read back through it on every liveness judgement, and ordering is taken from FieldClock stamps compared through the clock road. SIL-12 — counts and identifiers enter as WaveScalars; release-to-zero is judged on the waveform's crossing reading. No upstream source stands for this concept entry; this is the field-native implementation. Flagged dependencies named exactly as intake did: python-gc (entry 11, Board P-005) and swift-arc (entry 17, Board P-005)."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _stamp_compare
from sil02_cache_expiry import ResidentInstanceStore
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def field_resident(values): return ResidentArray([float(v) for v in values])

class _Resident:
    """One owned object's resident record — the unit that stands in
    the ResidentInstanceStore. Its identifier and its reference
    count are WaveScalars; its birth and last-operation stamps are
    FieldClock readings; the guest value itself stays a guest value,
    held by the record."""
    __slots__=("hid","count","value","born_stamp","last_stamp")
    def __init__(self,hid_ws,count_ws,value,stamp):
        self.hid=hid_ws; self.count=count_ws; self.value=value
        self.born_stamp=stamp; self.last_stamp=stamp

class WeakHandle:
    def __init__(self,store,hid): self._store=store; self._hid=int(WaveScalar(float(hid)).classical)
    def upgrade(self):
        return self._hid if self._store.is_alive(self._hid) else None
    def is_alive(self): return self._store.is_alive(self._hid)

class Store:
    """The reference-counting/ownership surface over resident records.

    There is no plain dict of objects, no plain _Obj with a plain
    count, and no plain counter beside the forms: identifiers and
    counts are WaveScalars inside the resident records, the records
    stand registered in `self._store` (a ResidentInstanceStore),
    the identifier index and the count rows are ResidentArrays
    built through `field_resident` and read back on every judgement,
    and the next-identifier, retained, released and freed counters
    are WaveScalars read back at the point of use. The store's
    register/get form keys a registration by (key, id(obj)), so
    `self._adapter` holds the record references that form needs —
    the adapter holds references only; every read and write of the
    ownership table passes through the store's register/get.
    A freed record stays registered, its count standing at the
    waveform's crossing, so post-free count/get/weak readings match
    the documented surface; liveness is judged from that crossing
    reading, never from a plain alive flag.
    """
    def __init__(self):
        self._store=ResidentInstanceStore()
        self._adapter=[]
        self._oids=field_resident([])
        self._counts=field_resident([])
        self._next=WaveScalar(1.0)
        self._retained=WaveScalar(0.0)
        self._released=WaveScalar(0.0)
        self._freed=WaveScalar(0.0)
        self._motion=1
    # -- form readings -------------------------------------------------
    def _next_step(self):
        self._motion+=1; return self._motion
    def _oid_readings(self):
        return [int(WaveScalar(v).classical) for v in self._oids.to_list()]
    def _count_readings(self):
        return [WaveScalar(v) for v in self._counts.to_list()]
    def _sync_counts(self):
        """The count rows stand in a ResidentArray, re-entered from
        the resident records' WaveScalar readings on every mutation
        through the `field_resident` road helper."""
        self._counts=field_resident([rec.count.classical for rec in self._records_in_stamp_order()])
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
    def _records(self):
        return self._records_in_stamp_order()
    def _count_reading(self, hid):
        """One object's count, read back from its ResidentArray row."""
        i=self._index_of(hid)
        if i is None: raise KeyError(int(WaveScalar(float(hid)).classical))
        return self._count_readings()[i]
    def _is_crossing(self, hid):
        """The waveform-crossing reading of one object's count row:
        classical zero is phi's crossing — the freed state."""
        return self._count_reading(hid).is_crossing
    # -- ownership surface ---------------------------------------------
    def new(self,value):
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        hid_ws=WaveScalar(self._next.classical, self._next_step())
        self._next=WaveScalar(hid_ws.classical+1.0)
        rec=_Resident(hid_ws, WaveScalar(1.0, self._next_step()), value, stamp)
        self._store.register(int(hid_ws.classical), rec)
        self._adapter.append(rec)
        self._oids=field_resident([float(o) for o in self._oid_readings()]+[float(hid_ws.classical)])
        self._sync_counts()
        return int(hid_ws.classical)
    create=new
    def get(self,hid): return self._require(hid).value
    def set(self,hid,value): self._require(hid).value=value
    def count(self,hid):
        self._require(hid)
        return int(self._count_reading(hid).classical)
    def is_alive(self,hid):
        if self._lookup(hid) is None: return False
        return not self._is_crossing(hid)
    def retain(self,hid):
        rec=self._require(hid)
        rec.count=WaveScalar(rec.count.classical+1.0, self._next_step())
        rec.last_stamp=_CLOCK.now(); _STAMPS.append(rec.last_stamp)
        self._retained=WaveScalar(self._retained.classical+1.0)
        self._sync_counts()
        return int(self._count_reading(hid).classical)
    def release(self,hid):
        rec=self._require(hid)
        rec.count=WaveScalar(rec.count.classical-1.0, self._next_step())
        rec.last_stamp=_CLOCK.now(); _STAMPS.append(rec.last_stamp)
        self._released=WaveScalar(self._released.classical+1.0)
        self._sync_counts()
        # Release-to-zero judged on the form's reading: the count
        # read back from its ResidentArray row stands at the
        # waveform's crossing.
        if self._is_crossing(hid):
            rec.value=None
            self._freed=WaveScalar(self._freed.classical+1.0)
            return True
        return False
    def weak(self,hid): return WeakHandle(self,hid)
    def transfer(self,hid): return int(WaveScalar(float(hid)).classical)
    def live_count(self):
        live=[1.0 for rec in self._records() if not self._is_crossing(int(rec.hid.classical))]
        return int(field_resident(live).sum())
    def stats(self): return {"retained":int(self._retained.classical),"released":int(self._released.classical),"freed":int(self._freed.classical),"live":self.live_count()}
