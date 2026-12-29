import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
memory-mapped-files-persistent-memory — CONCEPT, converted side is the field-native implementation of the documented mmap/persistent-memory surface. Status: RUN at the concept label. Roads applied: SIL-07 (dominant) — mapping contents stand in a ResidentArray in the holographic store, addressed through the spacing ladder, and every read/write/resize runs on that resident form and its read-backs; SIL-02 — sync state is stamped on the FieldClock; SIL-06 — a mapping's own timestamps are guest data and stand unchanged, carried alongside, while the freshness the library judges by is judged on field stamps through the JudgedTimestamp road's own judgement methods (age, is_fresh, is_older_than). There was no upstream source for this entry (intake, P-005 section 5); the record states that plainly. Its priced dependency pmdk converts on this same board (Board P-005, entry 10) — named in the record exactly as intake flagged it."""
from sil01_host_clock import FieldClock
from sil07_value_arrays import ResidentArray
from sil06_fs_timestamps import JudgedTimestamp

_STORE = {}  # name -> {"resident": ResidentArray, "syncs": int, "writes": int, "guest_stamp": object, "judged": JudgedTimestamp}
_CLOCK = FieldClock()

def _contents(rec):
    """The mapping's contents, read back from the resident form."""
    return rec["resident"].to_list()

def create(name, size, guest_stamp=None):
    if str(name) in _STORE: raise ValueError("mapping already exists")
    if int(size) < 1: raise ValueError("size starts at 1")
    _STORE[str(name)] = {"resident": ResidentArray([0.0] * int(size)), "syncs": 0, "writes": 0,
                         "guest_stamp": guest_stamp, "judged": JudgedTimestamp(guest_stamp=guest_stamp, clock=_CLOCK)}
    return Mapping(str(name))
def open_existing(name):
    if str(name) not in _STORE: raise KeyError(name)
    return Mapping(str(name))
def exists(name): return str(name) in _STORE
def delete(name):
    return _STORE.pop(str(name), None) is not None
def names(): return sorted(_STORE.keys())

class Mapping:
    def __init__(self, name):
        self.name = str(name); self._closed = False
    def _rec(self):
        if self._closed: raise ValueError("mapping is closed")
        return _STORE[self.name]
    @property
    def size(self): return len(self._rec()["resident"])
    def write(self, offset, data):
        rec = self._rec(); data = bytes(data)
        if int(offset) < 0 or int(offset) + len(data) > len(rec["resident"]): raise ValueError("write out of bounds")
        values = _contents(rec)
        values[int(offset):int(offset) + len(data)] = [float(b) for b in data]
        rec["resident"] = ResidentArray(values); rec["writes"] += 1
        return len(data)
    def read(self, offset, count):
        rec = self._rec()
        if int(offset) < 0 or int(offset) + int(count) > len(rec["resident"]): raise ValueError("read out of bounds")
        values = _contents(rec)
        return bytes(int(values[i]) for i in range(int(offset), int(offset) + int(count)))
    def sync(self):
        rec = self._rec(); rec["syncs"] += 1
        rec["judged"] = JudgedTimestamp(guest_stamp=rec["guest_stamp"], clock=_CLOCK)
        return True
    def resize(self, new_size):
        rec = self._rec()
        if int(new_size) < 1: raise ValueError("size starts at 1")
        values = _contents(rec)
        if int(new_size) > len(values): values.extend([0.0] * (int(new_size) - len(values)))
        else: del values[int(new_size):]
        rec["resident"] = ResidentArray(values)
        return len(rec["resident"])
    def close(self): self._closed = True; return True
    def stats(self):
        rec = self._rec()
        return {"name": self.name, "size": len(rec["resident"]), "syncs": rec["syncs"],
                "writes": rec["writes"], "guest_stamp": rec["guest_stamp"]}
    def guest_stamp(self): return self._rec()["guest_stamp"]
    def field_stamp(self): return self._rec()["judged"].field_stamp
    def address_spacing(self, index): return self._rec()["resident"].address_spacing(int(index))
    def age(self): return self._rec()["judged"].age()
    def is_fresh(self, ttl): return self._rec()["judged"].is_fresh(float(ttl))
    def is_older_than(self, other): return self._rec()["judged"].is_older_than(other._rec()["judged"])
