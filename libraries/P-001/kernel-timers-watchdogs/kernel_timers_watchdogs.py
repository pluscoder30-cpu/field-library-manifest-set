"""kernel-timers-watchdogs — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN."""
import sys as _sys
from pathlib import Path as _P
_r = _P(__file__).resolve().parents[3] / "board-000" / "roads"
if str(_r) not in _sys.path: _sys.path.insert(0, str(_r))
from sil01_host_clock import FieldClock, PHI_INV2, elapsed as _elapsed
from sil03_sleep_pacing import FieldDeadline
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
# One timer in the resident store, five resident values wide:
# handle, due field-clock stamp, delay in field-clock units, periodic flag (1 = one-shot, 2 = periodic),
# creation field-clock stamp (the ordering tie-break, taken on the ordering FieldClock at add time).
_ROW = 5
_ONESHOT = 1.0; _PERIODIC = 2.0
def _steps_between(start_stamp, end_stamp):
    return int(round(_elapsed(start_stamp, end_stamp) / PHI_INV2))
class TimerService:
    """Timers fire on the field clock: advance() steps the FieldClock and firing is judged by comparing each timer's due field-clock stamp, read back from the ResidentArray, against the current FieldClock reading."""
    def __init__(self):
        self.clock = FieldClock()
        self._order_clock = FieldClock()
        self._creation_stamp = self.clock.stamp()
        self._now_stamp = self._creation_stamp
        self.now_step = 0
        self._resident = ResidentArray([])
        self._next_handle = 1
        self._names = {}
        self.fired = []
    def _read_rows(self):
        flat = self._resident.to_list()
        return [tuple(flat[i:i + _ROW]) for i in range(0, len(flat), _ROW)]
    def _sync(self, rows):
        self._resident = ResidentArray([float(v) for row in rows for v in row])
    def add_timer(self, name, delay, periodic=False):
        if delay < 1: raise ValueError("delay starts at 1: 0 does not exist")
        delay_wave = WaveScalar(float(delay))
        delay_units = delay_wave.classical * PHI_INV2
        due_stamp = self._now_stamp + delay_units
        order_stamp = self._order_clock.stamp()
        handle = self._next_handle; self._next_handle += 1
        self._names[handle] = name
        rows = self._read_rows()
        rows = [r for r in rows if self._names.get(int(r[0])) != name]
        rows.append((float(handle), due_stamp, delay_units, _PERIODIC if periodic else _ONESHOT, order_stamp))
        self._sync(rows)
        return name
    def cancel(self, name):
        rows = self._read_rows()
        kept = [r for r in rows if self._names.get(int(r[0])) != name]
        if len(kept) == len(rows): return False
        self._sync(kept)
        return True
    def advance(self, steps=1):
        fired_now = []
        for _ in range(int(steps)):
            self._now_stamp = self.clock.now()
            self.now_step = _steps_between(self._creation_stamp, self._now_stamp)
            rows = self._read_rows()
            due_rows = sorted([r for r in rows if round(_elapsed(r[1], self._now_stamp), 9) >= 0], key=lambda r: (r[1], r[4]))
            if not due_rows: continue
            due_handles = {int(r[0]) for r in due_rows}
            kept = []
            for r in rows:
                if int(r[0]) not in due_handles: kept.append(r)
            for r in due_rows:
                name = self._names.get(int(r[0]))
                entry = (name, self.now_step)
                self.fired.append(entry); fired_now.append(entry)
                if r[3] == _PERIODIC: kept.append((r[0], r[1] + r[2], r[2], r[3], r[4]))
            self._sync(kept)
        return fired_now
    def pending(self):
        return sorted(self._names.get(int(r[0])) for r in self._read_rows())
class Watchdog:
    """A watchdog that expires unless fed within its field-clock budget: the budget stands as a FieldDeadline (SIL-03) whose deadline stamp is a FieldClock reading, and expiry is judged by comparing the current FieldClock reading against that deadline stamp."""
    def __init__(self, timeout):
        if timeout < 1: raise ValueError("timeout starts at 1: 0 does not exist")
        timeout_wave = WaveScalar(float(timeout))
        self.timeout = int(timeout_wave.classical)
        self._budget_units = timeout_wave.classical * PHI_INV2
        self.clock = FieldClock()
        self._deadline = FieldDeadline(self._budget_units, clock=self.clock)
        self._feed_stamp = self._deadline._start
        self._now_stamp = self._feed_stamp
        self.since_feed = 0
        self.expired = False
        self.expirations = []
    def _deadline_stamp(self):
        return self._deadline._start + self._deadline.budget
    def feed(self):
        self._deadline = FieldDeadline(self._budget_units, clock=self.clock)
        self._feed_stamp = self._deadline._start
        self._now_stamp = self._feed_stamp
        self.since_feed = 0
        self.expired = False
    def tick(self, steps=1):
        for _ in range(int(steps)):
            self._now_stamp = self.clock.now()
            self.since_feed = _steps_between(self._feed_stamp, self._now_stamp)
            if round(_elapsed(self._deadline_stamp(), self._now_stamp), 9) >= 0 and not self.expired:
                self.expired = True
                self.expirations.append(int(round(self._deadline.budget / PHI_INV2)))
        return self.expired
    def remaining(self):
        if self.expired: return 0
        return max(int(round(_elapsed(self._now_stamp, self._deadline_stamp()) / PHI_INV2)), 0)
