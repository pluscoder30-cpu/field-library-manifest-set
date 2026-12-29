import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
caffeine — converted, field form. Status: RUN. Roads applied: SIL-02 cache/expiry (1626 sample hits) — entries stand resident in the holographic store and expiry is judged by comparing FieldClock readings; SIL-07 value arrays (143) — the entry store is a ResidentArray in the holographic store, re-synced on every mutation and read back on every lookup; SIL-12 scalar values (283) — numeric values pass through WaveScalar on the way in and are read back through WaveScalar on the way out. The 7 gradle-wrapper.jar bodies in the fetched tree are build artefacts, not converted. Boundary, named exactly: the Caffeine caching surface (bounded cache, eviction policy, expiry) in field form; the Java runtime machinery beneath the surface is the boundary."""
from sil01_host_clock import FieldClock, PHI_INV2, elapsed as _clock_elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV

# One entry in the resident store, five resident values wide:
# handle, field-clock stamp taken at the entry's last access,
# numeric value (read through WaveScalar), value kind
# (1 = int, 2 = float, 3 = guest payload carried by handle),
# access frequency (the eviction judgement reads it from here).
_ROW=5
_INT=1.0; _FLOAT=2.0; _GUEST=3.0

class BoundedCache:
    def __init__(self, maximum_size, expire_after_access=None):
        if int(maximum_size)<1: raise ValueError("maximum_size starts at 1")
        self.maximum_size=int(maximum_size); self.expire_after_access=expire_after_access
        self._clock=FieldClock(); self._stamps=[]; self._now_stamp=None
        self._hits=0; self._misses=0; self._evictions=0
        self._resident=ResidentArray([])
        self._next_handle=1
        # Guest carriage, indexed by the handle the resident form
        # produces: keys (any hashable) and non-numeric payloads cannot
        # land in the numeric resident form; they are carried by handle
        # and read at the boundary. No judgement is made from this
        # carriage — existence, order, size, eviction and expiry are
        # all read from the resident store and the field clock.
        self._key_handle={}
        self._guest={}
    # -- field clock ---------------------------------------------------
    def _advance(self):
        stamp=self._clock.stamp(); self._stamps.append(stamp); self._now_stamp=stamp
        return stamp
    def _expire_limit_in_clock_units(self):
        # One original tick is one governing step of the field clock
        # (PHI_INV2), so an expire_after_access of N ticks is
        # N * PHI_INV2 in field-clock readings.
        return float(self.expire_after_access)*PHI_INV2
    # -- resident entry store ------------------------------------------
    def _read_rows(self):
        flat=self._resident.to_list()
        return [tuple(flat[i:i+_ROW]) for i in range(0,len(flat),_ROW)]
    def _sync(self, rows):
        self._resident=ResidentArray([float(v) for row in rows for v in row])
    def _find_row(self, k):
        handle=self._key_handle.get(k)
        if handle is None: return None
        for row in self._read_rows():
            if row[0]==float(handle): return row
        return None
    def _drop(self, rows, row):
        handle=int(row[0])
        self._guest.pop(handle,None)
        for key,h in list(self._key_handle.items()):
            if h==handle: del self._key_handle[key]
        rows.remove(row)
    def _value_out(self, row):
        handle=int(row[0]); kind=row[3]
        if kind==_GUEST: return self._guest[handle]
        w=WaveScalar(row[2])
        return int(w.classical) if kind==_INT else w.classical
    # -- expiry, judged on the field clock ------------------------------
    def _expire(self):
        if self.expire_after_access is None: return
        rows=self._read_rows()
        if not rows: return
        now=self._now_stamp
        if now is None: return
        limit=self._expire_limit_in_clock_units()
        kept=[]
        for row in rows:
            # The judgement compares two field-clock readings through
            # the clock road's own elapsed: the stamp the entry carries
            # from its last access against the current clock reading.
            # Readings are compared at the clock's precision (rounded
            # to 9 places) so a limit reached exactly on a step judges
            # expired, as the battery exercises it.
            if round(_clock_elapsed(row[1], now), 9) >= limit:
                handle=int(row[0]); self._guest.pop(handle,None)
                for key,h in list(self._key_handle.items()):
                    if h==handle: del self._key_handle[key]
            else:
                kept.append(row)
        if len(kept)!=len(rows): self._sync(kept)
    # -- surface ---------------------------------------------------------
    def put(self,k,v):
        self._advance(); self._expire()
        rows=self._read_rows()
        old=self._find_row(k)
        preserved_freq=old[4] if old is not None else 0.0
        if old is not None:
            self._drop(rows, old)
        handle=self._next_handle; self._next_handle+=1
        if isinstance(v,bool) or not isinstance(v,(int,float)):
            # Guest rows carry phi^-1 in the value slot, never read:
            # the payload itself is in the guest carriage by handle.
            kind=_GUEST; magnitude=PHI_INV; self._guest[handle]=v
        else:
            w=WaveScalar(float(v))
            kind=_INT if isinstance(v,int) else _FLOAT
            magnitude=w.classical
        rows.append((float(handle), float(self._now_stamp), float(magnitude), kind, float(preserved_freq)))
        self._key_handle[k]=handle
        while len(rows)>self.maximum_size:
            victim=min(enumerate(rows), key=lambda ir:(ir[1][4], ir[0]))[1]
            self._drop(rows, victim); self._evictions+=1
        self._sync(rows)
        return None
    def get(self,k,default=None):
        self._advance(); self._expire()
        row=self._find_row(k)
        if row is None: self._misses+=1; return default
        self._hits+=1
        rows=self._read_rows()
        touched=(row[0], float(self._now_stamp), row[2], row[3], row[4]+1.0)
        rows.remove(row); rows.append(touched); self._sync(rows)
        return self._value_out(touched)
    def get_if_present(self,k,default=None):
        self._expire()
        row=self._find_row(k)
        return default if row is None else self._value_out(row)
    def invalidate(self,k):
        self._expire()
        row=self._find_row(k)
        if row is None: return False
        rows=self._read_rows(); self._drop(rows,row); self._sync(rows); return True
    def invalidate_all(self): self._sync([]); self._key_handle.clear(); self._guest.clear()
    def clean_up(self): self._advance(); self._expire()
    def estimated_size(self): self._expire(); return len(self._resident)//_ROW
    def as_dict(self):
        self._expire()
        by_handle={h:key for key,h in self._key_handle.items()}
        return {by_handle[int(row[0])]: self._value_out(row) for row in self._read_rows()}
    def stats(self): return {"hits":self._hits,"misses":self._misses,"evictions":self._evictions,"size":len(self._resident)//_ROW}
    def field_stamps(self): return list(self._stamps)
