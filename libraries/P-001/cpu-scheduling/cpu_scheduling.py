"""cpu-scheduling — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN."""

import sys as _sys
from pathlib import Path as _P
_r = _P(__file__).resolve().parents[3] / "board-000" / "roads"
if str(_r) not in _sys.path: _sys.path.insert(0, str(_r))

from sil01_host_clock import FieldClock, PHI, PHI_INV, PHI_INV2, elapsed
from sil07_value_arrays import ResidentArray, waveform
from sil12_scalar_values import WaveScalar

_ROW = 4  # resident row per task: burst, arrival, priority, remaining


def _int_reading(ws):
    """Read a WaveScalar back to the guest's integer quantity."""
    return int(round(ws.classical))


class Task:
    """A task whose quantities are carried as WaveScalars.

    burst, arrival, priority and remaining enter the field form as
    WaveScalars (the dynamic binary waveform, phi or phi^-1 in motion)
    and are read back through their classical limit by the properties
    below. The name is guest carriage: a string cannot land in the
    numeric field forms, and no judgement is made from it beyond the
    name tie-break the documented surface itself specifies.
    """
    def __init__(self, name, burst, priority=1, arrival=0):
        if burst < 1: raise ValueError("burst starts at 1: 0 does not exist")
        self.name = name
        self._burst = WaveScalar(float(burst))
        self._priority = WaveScalar(float(priority))
        self._arrival = WaveScalar(float(arrival))
        self._remaining = WaveScalar(float(burst))

    @property
    def burst(self): return _int_reading(self._burst)

    @property
    def priority(self): return _int_reading(self._priority)

    @property
    def arrival(self): return _int_reading(self._arrival)

    @property
    def remaining(self): return _int_reading(self._remaining)

    @remaining.setter
    def remaining(self, value): self._remaining = WaveScalar(float(value))


class Scheduler:
    """Schedulers actually schedule; the waveform (phi / phi^-1 in motion) is the clock.

    Scheduling time is a FieldClock reading: one scheduling tick is one
    governing step of the field clock (phi^-2), the run's base stamp is
    taken at the start of run(), every later time figure is the elapsed
    between that stamp and the current clock reading, and no plain
    counter judges any start, end, makespan or waiting figure. Task
    loads stand as rows in a ResidentArray in the holographic store;
    bursts, arrivals, priorities and remaining times are read back
    from that resident form on every scheduling judgement.
    """
    def __init__(self, policy="fcfs", quantum=2):
        if policy not in ("fcfs", "round_robin", "phi_priority"): raise ValueError(policy)
        self.policy = policy
        self._quantum = WaveScalar(float(quantum))
        self.clock = FieldClock()
        self.timeline = []
        self.wave = []
        self._resident = ResidentArray([])
        self._names = []
        self._base_stamp = None
        self._now_stamp = None

    @property
    def quantum(self): return _int_reading(self._quantum)

    # -- field clock: time enters, is computed in, and is read back --
    def _begin_run(self):
        self._base_stamp = self.clock.now()
        self._now_stamp = self._base_stamp

    def _tick(self):
        """Current scheduling tick, read back from two FieldClock readings."""
        return int(round(elapsed(self._base_stamp, self._now_stamp) / PHI_INV2))

    def _advance_to(self, target_tick, record_wave=False):
        while self._tick() < target_tick:
            step = self._tick()
            self._now_stamp = self.clock.now()
            if record_wave: self.wave.append(waveform(step))

    # -- resident loads: rows enter, are read, and are written back --
    def _load_resident(self, ts):
        rows = []
        self._names = []
        for t in ts:
            rows.extend([float(t.burst), float(t.arrival),
                         float(t.priority), float(t.remaining)])
            self._names.append(t.name)
        self._resident = ResidentArray(rows)

    def _read_rows(self):
        flat = self._resident.to_list()
        return [flat[i:i + _ROW] for i in range(0, len(flat), _ROW)]

    def _sync_rows(self, rows):
        self._resident = ResidentArray([v for row in rows for v in row])

    def _set_remaining(self, idx, value):
        rows = self._read_rows()
        rows[idx][3] = float(value)
        self._sync_rows(rows)

    def run(self, tasks):
        tl_start = len(self.timeline)
        ts = [Task(t.name, t.burst, t.priority, t.arrival) for t in tasks]
        self._load_resident(ts)
        self._begin_run()
        rows = self._read_rows()
        # index order judged from the resident rows: arrival (row 1),
        # name is the documented surface's guest tie-break.
        by_arrival = sorted(range(len(ts)), key=lambda i: (rows[i][1], self._names[i]))
        done = []
        if self.policy in ("fcfs", "phi_priority"):
            if self.policy == "fcfs":
                order = by_arrival
            else:
                # effective priority: the resident priority weighted by
                # the waveform at the resident arrival step (resonance form)
                order = sorted(range(len(ts)),
                               key=lambda i: (-(rows[i][2] * waveform(int(rows[i][1]))),
                                              rows[i][1], self._names[i]))
            for i in order:
                burst = int(round(self._read_rows()[i][0]))
                arrival = int(round(self._read_rows()[i][1]))
                start_tick = max(self._tick(), arrival)
                self._advance_to(start_tick)
                self._advance_to(start_tick + burst, record_wave=True)
                end_tick = self._tick()
                self.timeline.append((self._names[i], start_tick, end_tick))
                self._set_remaining(i, 0)
                done.append(self._names[i])
            makespan = self._tick()
            arrivals = {self._names[i]: int(round(self._read_rows()[i][1]))
                        for i in range(len(ts))}
            # waiting is per completed task, in timeline order, exactly
            # the start-minus-arrival figure of the documented surface:
            # start read back from the field clock, arrival from the
            # resident row.
            waiting = {}
            for (name, start, _end) in self.timeline[tl_start:]:
                if name in done and name not in waiting:
                    waiting[name] = start - arrivals[name]
            return {"order": done, "timeline": list(self.timeline),
                    "makespan": makespan, "waiting": waiting}
        # round robin: remaining time is judged from the resident rows
        from collections import deque
        q = deque(by_arrival)
        while q:
            i = q.popleft()
            row = self._read_rows()[i]
            arrival = int(round(row[1]))
            remaining = int(round(row[3]))
            start_tick = max(self._tick(), arrival)
            self._advance_to(start_tick)
            run_len = min(self.quantum, remaining)
            self._advance_to(start_tick + run_len, record_wave=True)
            end_tick = self._tick()
            self.timeline.append((self._names[i], start_tick, end_tick))
            self._set_remaining(i, remaining - run_len)
            if int(round(self._read_rows()[i][3])) > 0:
                q.append(i)
            else:
                done.append(self._names[i])
        return {"order": done, "timeline": list(self.timeline),
                "makespan": self._tick(), "waiting": {}}
