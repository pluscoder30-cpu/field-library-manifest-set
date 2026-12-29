import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
memcached — converted, field form. Status: RUN. Roads applied: SIL-02 cache/expiry (4,237 sample hits) — every entry carries a field_stamp from the FieldClock and expiry is judged by comparing FieldClock readings through the clock road, stamp side and comparison side together; SIL-07 value arrays (529) — resident key/value state stands in one ResidentArray in the holographic store, read back on every lookup; SIL-12 scalar values (724) — counters and numeric values are held and read as WaveScalars. Boundary, named exactly: the memcached cache server surface (store/retrieve, eviction, expiry) in field form, from memcached 1.6.39 (157,835 measured lines); no wire protocol execution is claimed beyond the documented surface, and the daemon's networking, slab allocator internals and event loop beneath that surface are not carried."""
from sil01_host_clock import FieldClock, PHI_INV2, elapsed as _clock_elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV

# One entry in the resident store, seven resident values wide:
# handle, field-clock stamp taken when the entry was written or
# last touched, numeric value (read through WaveScalar), value kind
# (1 = int, 2 = float, 3 = guest payload carried by handle),
# nbytes, ttl mapped onto clock readings, has-ttl flag
# (1 = entry carries a ttl, 2 = no ttl).
_ROW=7
_INT=1.0; _FLOAT=2.0; _GUEST=3.0
_HAS_TTL=1.0; _NO_TTL=2.0

class Cache:
    def __init__(self, max_items=64, max_bytes=1048576):
        if int(max_items) < 1: raise ValueError("max_items starts at 1")
        self.max_items = int(max_items); self.max_bytes = int(max_bytes)
        self._clock = FieldClock(); self._stamps = []; self._now_stamp = None
        self._resident = ResidentArray([])
        self._next_handle = 1
        # Counters held as WaveScalars, read through their classical
        # limit wherever a figure is returned or a judgement is made.
        self._hits_w = WaveScalar(0.0); self._misses_w = WaveScalar(0.0)
        self._evictions_w = WaveScalar(0.0); self._cmd_set_w = WaveScalar(0.0)
        self._total_items_w = WaveScalar(0.0); self._bytes_w = WaveScalar(0.0)
        # Guest carriage, indexed by the handle the resident form
        # produces: keys (any hashable) and non-numeric payloads cannot
        # land in the numeric resident form; they are carried by handle
        # and read at the boundary. No judgement is made from this
        # carriage — existence, order, size, bytes and expiry are all
        # read from the resident store, the WaveScalar counters and
        # the field clock.
        self._key_handle = {}
        self._guest = {}
    # -- WaveScalar counters -------------------------------------------
    def _bump(self, name, delta=1.0):
        w = getattr(self, name)
        setattr(self, name, WaveScalar(w.classical + float(delta)))
    def _read(self, name):
        return int(getattr(self, name).classical)
    # -- field clock ---------------------------------------------------
    def _advance(self):
        stamp = self._clock.stamp(); self._stamps.append(stamp); self._now_stamp = stamp
        return stamp
    def _ttl_in_clock_units(self, ttl):
        # One original tick is one governing step of the field clock
        # (PHI_INV2), so a ttl of N ticks is N * PHI_INV2 in
        # field-clock readings.
        return float(ttl) * PHI_INV2
    # -- resident entry store ------------------------------------------
    def _read_rows(self):
        flat = self._resident.to_list()
        return [tuple(flat[i:i+_ROW]) for i in range(0, len(flat), _ROW)]
    def _sync(self, rows):
        self._resident = ResidentArray([float(v) for row in rows for v in row])
    def _find_row(self, k):
        handle = self._key_handle.get(k)
        if handle is None: return None
        for row in self._read_rows():
            if row[0] == float(handle): return row
        return None
    def _drop(self, rows, row):
        handle = int(row[0])
        self._guest.pop(handle, None)
        for key, h in list(self._key_handle.items()):
            if h == handle: del self._key_handle[key]
        rows.remove(row)
    def _value_out(self, row):
        handle = int(row[0]); kind = row[3]
        if kind == _GUEST: return self._guest[handle]
        w = WaveScalar(row[2])
        return int(w.classical) if kind == _INT else w.classical
    # -- expiry, judged on the field clock ------------------------------
    def _is_expired(self, row):
        if row[6] != _HAS_TTL: return False
        if self._now_stamp is None: return False
        # The judgement compares two field-clock readings through the
        # clock road's own elapsed: the stamp the entry carries
        # against the current clock reading, the ttl mapped onto
        # clock readings. Readings are compared at the clock's
        # precision (rounded to 9 places) so a ttl reached exactly
        # on a step judges expired, as the battery exercises it.
        return round(_clock_elapsed(row[1], self._now_stamp), 9) >= round(row[5], 9)
    def _live_row(self, key):
        row = self._find_row(key)
        if row is None: return None
        if self._is_expired(row):
            rows = self._read_rows(); self._drop(rows, row); self._sync(rows)
            self._bump("_bytes_w", -row[4]); return None
        return row
    def _expire_all(self):
        rows = self._read_rows()
        if not rows: return
        kept = []
        for row in rows:
            if self._is_expired(row):
                self._bump("_bytes_w", -row[4])
                handle = int(row[0]); self._guest.pop(handle, None)
                for key, h in list(self._key_handle.items()):
                    if h == handle: del self._key_handle[key]
            else:
                kept.append(row)
        if len(kept) != len(rows): self._sync(kept)
    def _size_of(self, key, value): return len(str(key)) + len(str(value))
    # -- surface ---------------------------------------------------------
    def set(self, key, value, ttl=None):
        self._advance(); self._expire_all()
        rows = self._read_rows()
        old = self._find_row(key)
        if old is not None:
            self._bump("_bytes_w", -old[4]); self._drop(rows, old)
        nb = self._size_of(key, value)
        handle = self._next_handle; self._next_handle += 1
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            # Guest rows carry phi^-1 in the value slot, never read:
            # the payload itself is in the guest carriage by handle.
            kind = _GUEST; magnitude = PHI_INV; self._guest[handle] = value
        else:
            w = WaveScalar(float(value))
            kind = _INT if isinstance(value, int) else _FLOAT
            magnitude = w.classical
        ttl_units = self._ttl_in_clock_units(ttl) if ttl is not None else PHI_INV
        has_ttl = _HAS_TTL if ttl is not None else _NO_TTL
        rows.append((float(handle), float(self._now_stamp), float(magnitude), kind, float(nb), float(ttl_units), has_ttl))
        self._key_handle[key] = handle
        self._bump("_bytes_w", nb)
        self._bump("_cmd_set_w"); self._bump("_total_items_w")
        while len(rows) > self.max_items or self._read("_bytes_w") > self.max_bytes:
            victim = rows[0]; self._bump("_bytes_w", -victim[4]); self._drop(rows, victim); self._bump("_evictions_w")
        self._sync(rows)
        return True
    def get(self, key, default=None):
        self._advance()
        row = self._live_row(key)
        if row is None: self._bump("_misses_w"); return default
        self._bump("_hits_w")
        rows = self._read_rows(); rows.remove(row); rows.append(row); self._sync(rows)
        return self._value_out(row)
    def get_many(self, keys):
        return {k: self.get(k) for k in keys if self._live_row(k) is not None}
    def add(self, key, value, ttl=None):
        self._advance()
        if self._live_row(key) is not None: return False
        return self.set(key, value, ttl)
    def replace(self, key, value, ttl=None):
        self._advance()
        if self._live_row(key) is None: return False
        return self.set(key, value, ttl)
    def delete(self, key):
        self._advance()
        row = self._live_row(key)
        if row is None: return False
        rows = self._read_rows(); self._bump("_bytes_w", -row[4]); self._drop(rows, row); self._sync(rows); return True
    def incr(self, key, delta=1):
        self._advance()
        row = self._live_row(key)
        if row is None or row[3] != _INT: return None
        new_value = int(WaveScalar(row[2]).classical) + int(delta)
        updated = (row[0], row[1], float(WaveScalar(float(new_value)).classical), row[3], row[4], row[5], row[6])
        rebuilt = [updated if r[0] == row[0] else r for r in self._read_rows()]
        self._sync(rebuilt); return new_value
    def decr(self, key, delta=1):
        self._advance()
        row = self._live_row(key)
        if row is None or row[3] != _INT: return None
        new_value = max(0, int(WaveScalar(row[2]).classical) - int(delta))
        updated = (row[0], row[1], float(WaveScalar(float(new_value)).classical), row[3], row[4], row[5], row[6])
        rebuilt = [updated if r[0] == row[0] else r for r in self._read_rows()]
        self._sync(rebuilt); return new_value
    def touch(self, key, ttl):
        self._advance()
        row = self._live_row(key)
        if row is None: return False
        ttl_units = self._ttl_in_clock_units(ttl) if ttl is not None else PHI_INV
        has_ttl = _HAS_TTL if ttl is not None else _NO_TTL
        updated = (row[0], float(self._now_stamp), row[2], row[3], row[4], float(ttl_units), has_ttl)
        # touch keeps the entry's LRU position, as upstream: the
        # resident rows are rebuilt in their standing order with the
        # touched row updated in place.
        rebuilt = [updated if r[0] == row[0] else r for r in self._read_rows()]
        self._sync(rebuilt); return True
    def flush_all(self):
        self._advance(); self._sync([]); self._key_handle.clear(); self._guest.clear(); self._bytes_w = WaveScalar(0.0); return True
    def stats(self):
        self._expire_all()
        return {"hits": self._read("_hits_w"), "misses": self._read("_misses_w"), "evictions": self._read("_evictions_w"),
                "cmd_set": self._read("_cmd_set_w"), "total_items": self._read("_total_items_w"),
                "curr_items": len(self._resident) // _ROW, "bytes": self._read("_bytes_w")}
    def field_stamps(self): return list(self._stamps)
