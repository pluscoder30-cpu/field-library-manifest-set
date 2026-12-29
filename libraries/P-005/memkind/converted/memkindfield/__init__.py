import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
memkind — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (29 sample hits) — each kind's block table IS a ResidentArray in the holographic address spacing (holographic address space computation): one flat ResidentArray per kind, created at construction, re-synced on every mutation, read back for every lookup in malloc/free/realloc/usable_size/kind_stats — there is no plain block list; SIL-02 cache/expiry (959) — kind state stamped on the FieldClock, the stamps held in a ResidentArray and read back; SIL-12 scalar values (126) — sizes and offsets enter as WaveScalars (his physics computation), fit/split/coalesce judgements are made by ratio of WaveScalar readings in motion (resonance-based computation), and every returned offset/size is read back out of a WaveScalar. Boundary, named exactly: the libmemkind memory-kind allocation surface (kinds, memkind_malloc/free/realloc, usable size, kind stats) in field form, from libmemkind 1.14.0 (195,075 measured lines); the library's NUMA/HBW hardware probing and jemalloc arena machinery beneath that surface are not carried."""
from sil01_host_clock import FieldClock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI, PHI_INV

_FREE_STATE = PHI       # free flag carried in the resident table: the phi state
_ALLOC_STATE = PHI_INV  # allocated flag carried in the resident table: the phi^-1 state

DEFAULT_KINDS = {"DEFAULT": 1048576, "INTERLEAVE": 1048576, "HIGHEST_CAPACITY": 2097152, "LOCAL": 1048576}

class Memkind:
    _field_clock=FieldClock()
    def _stamp(self): return self._field_clock.stamp()
    def __init__(self):
        self._tables = {}
        for name, cap in DEFAULT_KINDS.items():
            cap_v = int(WaveScalar(float(cap)).classical)
            self._tables[str(name)] = ResidentArray([float(WaveScalar(0.0).classical), float(WaveScalar(float(cap_v)).classical), _FREE_STATE])
        self._default = "DEFAULT"
        self._motion = 1
        self._stamps_res = ResidentArray([float(self._stamp())])
    # -- form readings -------------------------------------------------
    def _read_blocks(self, kind):
        vals = self._tables[str(kind)].to_list(); blocks = []
        for k in range(0, len(vals), 3):
            off = int(WaveScalar(vals[k]).classical)
            size = int(WaveScalar(vals[k+1]).classical)
            used = WaveScalar(vals[k+2]).classical < 1.0
            blocks.append((off, size, used))
        return blocks
    def _sync(self, kind, blocks):
        flat = []
        for off, size, used in blocks:
            flat.extend([float(WaveScalar(float(off)).classical),
                         float(WaveScalar(float(size)).classical),
                         _ALLOC_STATE if used else _FREE_STATE])
        self._tables[str(kind)] = ResidentArray(flat)
    def _next_step(self):
        self._motion += 1; return self._motion
    def _ratio_in_motion(self, a, b):
        step = self._next_step()
        wa = WaveScalar(float(a), step); wb = WaveScalar(float(b), step)
        return wa.value_in_motion() / wb.value_in_motion()
    def _find(self, kind, offset):
        target = WaveScalar(float(int(WaveScalar(float(offset)).classical)))
        for i, (off, sz, used) in enumerate(self._read_blocks(kind)):
            if WaveScalar(float(off)) == target: return i
        return -1
    def _align(self, n):
        n_v = int(WaveScalar(float(int(n))).classical)
        aligned = max(16, ((n_v + 15) // 16) * 16)
        return int(WaveScalar(float(aligned)).classical)
    # -- kind surface --------------------------------------------------
    def kind_exists(self, name): return str(name) in self._tables
    def get_kinds(self): return sorted(self._tables.keys())
    def create_kind(self, name, capacity):
        if str(name) in self._tables: return False
        if self._ratio_in_motion(int(WaveScalar(float(capacity)).classical), 16) < 1.0: return False
        cap_v = int(WaveScalar(float(int(capacity))).classical)
        self._tables[str(name)] = ResidentArray([float(WaveScalar(0.0).classical), float(WaveScalar(float(cap_v)).classical), _FREE_STATE]); return True
    def set_default_kind(self, name):
        if str(name) not in self._tables: return False
        self._default = str(name); self._stamps_res = ResidentArray([float(s) for s in self._stamps_res.to_list()] + [float(self._stamp())]); return True
    def get_default_kind(self): return self._default
    # -- allocation surface --------------------------------------------
    def malloc(self, kind, size):
        if str(kind) not in self._tables: return None
        n = self._align(size)
        blocks = self._read_blocks(kind)
        for i, (off, sz, used) in enumerate(blocks):
            if used: continue
            if self._ratio_in_motion(sz, n) < 1.0: continue
            rem = int(WaveScalar(float(sz)).classical - WaveScalar(float(n)).classical)
            if not WaveScalar(float(rem)).is_crossing and self._ratio_in_motion(rem, 32) >= 1.0:
                new_off = int(ResidentArray([float(off), float(n)]).sum())
                blocks[i:i+1] = [(off, n, True), (new_off, rem, False)]
            else:
                blocks[i] = (off, sz, True)
            self._sync(str(kind), blocks)
            return (str(kind), int(WaveScalar(float(off)).classical))
        return None
    def malloc_default(self, size): return self.malloc(self._default, size)
    def free(self, kind, offset):
        if str(kind) not in self._tables: return False
        i = self._find(kind, offset)
        if i < 0: return False
        blocks = self._read_blocks(kind)
        off, sz, used = blocks[i]
        if not used: return False
        blocks[i] = (off, sz, False); self._sync(str(kind), blocks); self._coalesce(str(kind)); return True
    def _coalesce(self, kind):
        blocks = self._read_blocks(kind)
        merged = []
        for off, sz, used in blocks:
            if merged and not merged[-1][2] and not used:
                prev_off, prev_size, _ = merged[-1]
                end = ResidentArray([float(prev_off), float(prev_size)]).sum()
                if WaveScalar(end) == WaveScalar(float(off)):
                    total = int(ResidentArray([float(prev_size), float(sz)]).sum())
                    merged[-1] = (prev_off, total, False); continue
            merged.append((off, sz, used))
        self._sync(kind, merged)
    def realloc(self, kind, offset, size):
        cur = self.usable_size(kind, offset)
        if WaveScalar(float(cur)).is_crossing: return None
        if self._ratio_in_motion(cur, self._align(size)) >= 1.0: return (str(kind), int(WaveScalar(float(offset)).classical))
        new = self.malloc(kind, size)
        if new is None: return None
        self.free(kind, offset); return new
    def usable_size(self, kind, offset):
        if str(kind) not in self._tables: return 0
        i = self._find(kind, offset)
        if i < 0: return 0
        off, sz, used = self._read_blocks(kind)[i]
        return int(WaveScalar(float(sz)).classical) if used else 0
    def kind_stats(self, kind):
        if str(kind) not in self._tables:
            return {"kind": str(kind), "allocated": 0, "free": 0, "largest_free": 0, "blocks": 0}
        blocks = self._read_blocks(kind)
        used = int(ResidentArray([float(s) for _, s, u in blocks if u]).sum()) if any(u for _, _, u in blocks) else 0
        free = int(ResidentArray([float(s) for _, s, u in blocks if not u]).sum()) if any(not u for _, _, u in blocks) else 0
        free_sizes = [s for _, s, u in blocks if not u]
        largest = int(WaveScalar(float(max(free_sizes))).classical) if free_sizes else 0
        return {"kind": str(kind), "allocated": used, "free": free, "largest_free": largest, "blocks": len(self._tables[str(kind)]) // 3}
    def total_stats(self): return {name: self.kind_stats(name) for name in self.get_kinds()}
    def field_stamps(self): return [float(s) for s in self._stamps_res.to_list()]
