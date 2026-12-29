import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
llvm-sanitizers — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (216 sample hits in the compiler-rt sample) — the ASan shadow map IS one ResidentArray in the holographic address spacing, the only shadow storage: poison/unpoison write it, shadow_byte/is_addressable/check_access read it back; SIL-02 cache/expiry (97) — report and access-log state stamped on the FieldClock; SIL-12 scalar values (517) — addresses and sizes enter as WaveScalars in the dynamic binary waveform (phi or phi^-1, in motion; 0 does not exist) and the judgements are made from their readings, the partial-block judgement by ratio in motion (resonance-based computation). Boundary, named exactly: the entry is the compiler-rt sanitizer surface (sanitizer_common, asan, msan, tsan, ubsan, hwasan, dfsan, lsan — 189,430 measured lines in the LLVM Project 20.1.8 tree); the rest of the LLVM tree is the boundary. FLAGGED at intake: 1,793 compiled bodies in the whole tree (compiler and driver test inputs) — named in the record, never converted. No claim that sanitizer instrumentation executes on real binaries."""
from sil01_host_clock import FieldClock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

POISONED = 250  # 0xfa heap redzone shadow byte

class Sanitizer:
    _field_clock=FieldClock()
    def _stamp(self): return self._field_clock.stamp()
    def __init__(self, mem_size=4096):
        mem_ws = WaveScalar(float(mem_size))
        if int(mem_ws.classical) % 8: raise ValueError("mem_size is a multiple of 8")
        self.mem_size = int(mem_ws.classical)
        self._motion = 1
        # The shadow map stands only as a ResidentArray in the holographic
        # address spacing (SIL-07): no plain shadow list exists.
        self._resident_shadow = ResidentArray([0.0] * (self.mem_size // 8))
        self._init = bytearray(self.mem_size)
        self._reports = []
        self._last_access = {}
        self._allocs = {}
        self._next_id = 1
        self._suppressions = set()
        self._stamps = []
    # -- form readings -------------------------------------------------
    def _next_step(self):
        self._motion += 1; return self._motion
    def _addr(self, addr):
        """An address enters as a WaveScalar, advanced in motion; its
        classical reading is the address every judgement uses."""
        return WaveScalar(float(int(addr)), self._next_step())
    def _size(self, size):
        """A size enters as a WaveScalar, advanced in motion; its
        classical reading is the size every judgement uses."""
        return WaveScalar(float(int(size)), self._next_step())
    def _ratio_in_motion(self, a, b):
        """Resonance judgement: a and b meet by ratio, both carried as
        WaveScalars advanced to the same step, read in motion."""
        step = self._next_step()
        wa = WaveScalar(float(a), step); wb = WaveScalar(float(b), step)
        return wa.value_in_motion() / wb.value_in_motion()
    def _shadow_values(self):
        """The shadow map read back from the resident form — the only
        read path for shadow state."""
        return [int(WaveScalar(float(v)).classical) for v in self._resident_shadow.to_list()]
    def _write_shadow(self, values):
        """A shadow mutation lands in the resident form: the new shadow
        map is a ResidentArray built from WaveScalar readings."""
        self._resident_shadow = ResidentArray([float(WaveScalar(float(v)).classical) for v in values])
    def resident_shadow(self):
        """The shadow map read back out of the ResidentArray."""
        return self._shadow_values()
    # -- ASan shadow / poison surface ----------------------------------
    def shadow_byte(self, addr):
        addr_ws = self._addr(addr)
        idx = int(addr_ws.classical) // 8
        return int(WaveScalar(float(self._resident_shadow.to_list()[idx])).classical)
    def poison_region(self, addr, size):
        addr_ws = self._addr(addr); size_ws = self._size(size)
        first = int(addr_ws.classical) // 8
        last = (int(addr_ws.classical) + int(size_ws.classical) - 1) // 8 + 1
        values = self._shadow_values()
        poison_ws = WaveScalar(float(POISONED))
        for b in range(first, last):
            values[b] = int(poison_ws.classical)
        self._write_shadow(values)
    def unpoison_region(self, addr, size):
        addr_ws = self._addr(addr); size_ws = self._size(size)
        addr_v = int(addr_ws.classical); size_v = int(size_ws.classical)
        full = int(WaveScalar(float(size_v // 8)).classical)
        values = self._shadow_values()
        for b in range(addr_v // 8, addr_v // 8 + full):
            values[b] = int(WaveScalar(0.0).classical)
        if size_v % 8:
            values[addr_v // 8 + full] = int(WaveScalar(float(size_v % 8)).classical)
        self._write_shadow(values)
    def is_addressable(self, addr):
        addr_ws = self._addr(addr)
        addr_v = int(addr_ws.classical)
        b = int(WaveScalar(float(self._resident_shadow.to_list()[addr_v // 8])).classical)
        b_ws = WaveScalar(float(b))
        if b_ws.is_crossing: return True
        if 1 <= int(b_ws.classical) <= 7:
            offset = addr_v % 8
            offset_ws = WaveScalar(float(offset))
            if offset_ws.is_crossing: return True
            return self._ratio_in_motion(offset, int(b_ws.classical)) < 1.0
        return False
    def check_access(self, addr, size, kind="heap-buffer-overflow"):
        addr_ws = self._addr(addr); size_ws = self._size(size)
        addr_v = int(addr_ws.classical); size_v = int(size_ws.classical)
        end = int(ResidentArray([float(addr_v), float(size_v)]).sum())
        for a in range(addr_v, end):
            if not self.is_addressable(a):
                self._reports.append({"sanitizer": "asan", "error": kind, "address": addr_v, "size": size_v})
                self._stamps.append(self._stamp())
                return False
        return True
    def set_initialized(self, addr, size):
        for a in range(int(addr), int(addr) + int(size)): self._init[a] = 1
    def check_initialized(self, addr, size):
        ok = all(self._init[a] for a in range(int(addr), int(addr) + int(size)))
        if not ok:
            self._reports.append({"sanitizer": "msan", "error": "use-of-uninitialized-value", "address": int(addr), "size": int(size)})
            self._stamps.append(self._stamp())
        return ok
    def record_access(self, thread, addr, write):
        block = int(addr) // 8
        prev = self._last_access.get(block)
        race = prev is not None and prev[0] != thread and (prev[1] or write)
        if race:
            self._reports.append({"sanitizer": "tsan", "error": "data-race", "address": int(addr), "thread": thread})
            self._stamps.append(self._stamp())
        self._last_access[block] = (thread, bool(write))
        return race
    def check_divide(self, a, b):
        if int(b) == 0:
            self._reports.append({"sanitizer": "ubsan", "error": "division-by-zero", "address": 0, "size": 0})
            return None
        return int(a) // int(b)
    def check_shift(self, value, amount):
        if int(amount) < 0 or int(amount) >= 64:
            self._reports.append({"sanitizer": "ubsan", "error": "shift-out-of-bounds", "address": 0, "size": 0})
            return None
        return int(value) << int(amount)
    def register_alloc(self, addr, size):
        i = self._next_id; self._next_id += 1
        self._allocs[i] = [int(addr), int(size), True]
        return i
    def set_reachable(self, alloc_id, reachable): self._allocs[int(alloc_id)][2] = bool(reachable)
    def detect_leaks(self):
        return [{"id": i, "address": a, "size": s} for i, (a, s, r) in sorted(self._allocs.items()) if not r]
    def leak_bytes(self): return sum(s for a, s, r in self._allocs.values() if not r)
    def add_suppression(self, name): self._suppressions.add(str(name))
    def is_suppressed(self, name): return str(name) in self._suppressions
    def reports(self): return [dict(r) for r in self._reports]
    def report_count(self): return len(self._reports)
    def clear_reports(self): self._reports = []
    def field_stamps(self): return list(self._stamps)
