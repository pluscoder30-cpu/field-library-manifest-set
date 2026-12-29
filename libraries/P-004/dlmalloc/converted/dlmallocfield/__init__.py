import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
dlmalloc — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (4 sample hits) — the arena block table is a ResidentArray in the holographic store, re-synced on every mutation and read back for every lookup; SIL-12 scalar values (79) — sizes and offsets enter as WaveScalars and the allocation judgements (fit, split, coalesce) are made from the forms' readings, sizes meeting by ratio in motion; SIL-01 host clock — field-clock stamps are taken on every allocation, free, split and coalesce, held in a resident stamp table, and compared where dispatch is judged. SIL-02 cache/expiry (7) named in scan, no expiry surface in dlmalloc. Boundary, named exactly: the dlmalloc allocation surface (dlmalloc/dlfree/dlrealloc behaviour) in field form, from the canonical single file malloc.c 2.8.6; the boundary is the surface itself — the whole entry is one file, and the record says what of it the surface carries."""
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI, PHI_INV

_USED = PHI       # used flag carried in the resident table: the phi state
_FREE = PHI_INV   # free flag carried in the resident table: the phi^-1 state

class Allocator:
    _field_clock=FieldClock()
    def _stamp(self): return self._field_clock.stamp()
    def _resident(self): return self._table
    def __init__(self, arena_size):
        arena_ws = WaveScalar(float(arena_size))
        if int(arena_ws.classical) < 16: raise ValueError("arena too small")
        self.arena_size = int(arena_ws.classical)
        self._motion = 1
        self._table = ResidentArray([0.0, float(self.arena_size), _FREE])
        self._stamps = ResidentArray([self._stamp()])
    # -- form readings -------------------------------------------------
    def _read_blocks(self):
        vals = self._resident().to_list()
        blocks = []
        for k in range(0, len(vals), 3):
            off = int(WaveScalar(vals[k]).classical)
            size = int(WaveScalar(vals[k + 1]).classical)
            used = WaveScalar(vals[k + 2]).classical > 1.0
            blocks.append((off, size, used))
        return blocks
    def _read_stamps(self):
        return [float(s) for s in self._stamps.to_list()]
    def _sync(self, blocks, stamps):
        flat = []
        for off, size, used in blocks:
            flat.extend([float(WaveScalar(float(off)).classical),
                         float(WaveScalar(float(size)).classical),
                         _USED if used else _FREE])
        self._table = ResidentArray(flat)
        self._stamps = ResidentArray([float(s) for s in stamps])
    def _next_step(self):
        self._motion += 1
        return self._motion
    def _ratio_in_motion(self, a, b):
        """Resonance judgement: a and b meet by ratio, both carried as
        WaveScalars advanced to the same step, read in motion."""
        step = self._next_step()
        wa = WaveScalar(float(a), step)
        wb = WaveScalar(float(b), step)
        return wa.value_in_motion() / wb.value_in_motion()
    def _align(self, n):
        req = WaveScalar(float(n))
        aligned = max(8, ((int(req.classical) + 7) // 8) * 8)
        return int(WaveScalar(float(aligned)).classical)
    # -- allocation surface --------------------------------------------
    def dlmalloc(self, n):
        n = self._align(n)
        blocks = self._read_blocks(); stamps = self._read_stamps()
        for i, (off, size, used) in enumerate(blocks):
            if used: continue
            if self._ratio_in_motion(size, n) < 1.0: continue
            now = self._stamp()
            if _clock_compare(stamps[i], now) == 1: continue
            rem = int(WaveScalar(float(size)).classical - WaveScalar(float(n)).classical)
            rem_ws = WaveScalar(float(rem))
            blocks[i] = (off, n, True); stamps[i] = now
            if not rem_ws.is_crossing and self._ratio_in_motion(rem, 16) >= 1.0:
                new_off = int(ResidentArray([float(off), float(n)]).sum())
                blocks.insert(i + 1, (new_off, rem, False))
                stamps.insert(i + 1, self._stamp())
            else:
                blocks[i] = (off, size, True)
            self._sync(blocks, stamps)
            return int(WaveScalar(float(off)).classical)
        return None
    def dlfree(self, off):
        target = WaveScalar(float(off))
        blocks = self._read_blocks(); stamps = self._read_stamps()
        for i, (o, size, used) in enumerate(blocks):
            if WaveScalar(float(o)) == target and used:
                blocks[i] = (o, size, False); stamps[i] = self._stamp()
                self._sync(blocks, stamps); self._coalesce(); return True
        return False
    def _coalesce(self):
        blocks = self._read_blocks(); stamps = self._read_stamps()
        merged = []; merged_stamps = []
        for (o, size, used), st in zip(blocks, stamps):
            if merged and not merged[-1][2] and not used:
                prev_off, prev_size, _ = merged[-1]
                end = ResidentArray([float(prev_off), float(prev_size)]).sum()
                if WaveScalar(end) == WaveScalar(float(o)):
                    total = int(ResidentArray([float(prev_size), float(size)]).sum())
                    merged[-1] = (prev_off, total, False)
                    if _clock_compare(st, merged_stamps[-1]) == -1:
                        merged_stamps[-1] = st
                    continue
            merged.append((o, size, used)); merged_stamps.append(st)
        self._sync(merged, merged_stamps)
    def dlrealloc(self, off, n):
        target = WaveScalar(float(off)); cur = None
        for o, size, used in self._read_blocks():
            if WaveScalar(float(o)) == target and used: cur = size; break
        if cur is None: return None
        if self._ratio_in_motion(cur, self._align(n)) >= 1.0:
            return int(WaveScalar(float(off)).classical)
        new = self.dlmalloc(n)
        if new is None: return None
        self.dlfree(off); return new
    def usable_size(self, off):
        target = WaveScalar(float(off))
        for o, size, used in self._read_blocks():
            if WaveScalar(float(o)) == target and used:
                return int(WaveScalar(float(size)).classical)
        return 0
    def stats(self):
        blocks = self._read_blocks()
        used = int(ResidentArray([float(s) for _, s, u in blocks if u]).sum())
        free = int(ResidentArray([float(s) for _, s, u in blocks if not u]).sum())
        free_sizes = [s for _, s, u in self._read_blocks() if not u]
        largest = int(WaveScalar(float(max(free_sizes))).classical) if free_sizes else 0
        return {"allocated": used, "free": free, "largest_free": largest, "blocks": len(self._resident()) // 3}
    def blocks(self): return self._read_blocks()
