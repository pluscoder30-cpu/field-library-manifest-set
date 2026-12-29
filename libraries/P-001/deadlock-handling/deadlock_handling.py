"""deadlock-handling — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN."""

import sys as _sys
from pathlib import Path as _P
_r = _P(__file__).resolve().parents[3] / "board-000" / "roads"
if str(_r) not in _sys.path: _sys.path.insert(0, str(_r))

from sil01_host_clock import FieldClock, compare, elapsed
from sil04_thread_lock import FieldLock
from sil07_value_arrays import ResidentArray

_HOLD_ROW = 3  # resource index, owner process index, holder stamp (a FieldClock reading)
_WAIT_ROW = 3  # waiter process index, holder process index, request stamp (a FieldClock reading)

class DeadlockSystem:
    """Wait-for graph held in the resident store; cycle detection runs over
    the resident rows read back from that store, and recovery frees the
    victim's holdings from the same resident rows. Holder stamps — the
    FieldClock readings taken under the FieldLock at allocation — are
    stored in the holding rows and carry acquisition order."""
    def __init__(self):
        self.clock = FieldClock()
        self.lock = FieldLock(clock=self.clock)
        # The graph itself: resident rows in the holographic store.
        self._holds_resident = ResidentArray([])
        self._waits_resident = ResidentArray([])
        self._procs_resident = ResidentArray([])
        # Guest carriage only: process/resource names cannot land in the
        # numeric resident form, so names are carried beside it as a
        # name <-> index handle (indices start at 1: 0 does not exist).
        # No judgement is made from this carriage; every judgement below
        # is made from the resident rows or from FieldClock readings.
        self._proc_ids = {}
        self._proc_names = []
        self._res_ids = {}
        self._res_names = []

    # -- guest carriage: name <-> index handles at the boundary ----------
    def _proc_index(self, p):
        if p not in self._proc_ids:
            self._proc_names.append(p)
            self._proc_ids[p] = len(self._proc_names)  # 1-based
            self._procs_resident = ResidentArray(
                [float(i) for i in range(1, len(self._proc_names) + 1)])
        return self._proc_ids[p]
    def _res_index(self, r):
        if r not in self._res_ids:
            self._res_names.append(r)
            self._res_ids[r] = len(self._res_names)  # 1-based
        return self._res_ids[r]
    def _proc_name(self, idx):
        return self._proc_names[int(idx) - 1]
    def _res_name(self, idx):
        return self._res_names[int(idx) - 1]
    def _process_indices(self):
        return [int(v) for v in self._procs_resident.to_list()]

    # -- resident graph: rows out of / into the holographic store --------
    def _read_hold_rows(self):
        vals = self._holds_resident.to_list()
        return [vals[i:i + _HOLD_ROW] for i in range(0, len(vals), _HOLD_ROW)]
    def _read_wait_rows(self):
        vals = self._waits_resident.to_list()
        return [vals[i:i + _WAIT_ROW] for i in range(0, len(vals), _WAIT_ROW)]
    def _sync_holds(self, rows):
        self._holds_resident = ResidentArray([float(v) for row in rows for v in row])
    def _sync_waits(self, rows):
        self._waits_resident = ResidentArray([float(v) for row in rows for v in row])
    def _owner_index(self, res_idx):
        for row in self._read_hold_rows():
            if int(row[0]) == res_idx:
                return int(row[1])
        return None
    def _holdings_of(self, proc_idx):
        return [row for row in self._read_hold_rows() if int(row[1]) == proc_idx]

    # -- guest views, read back from the resident rows on every access ---
    @property
    def owner(self):
        return {self._res_name(row[0]): self._proc_name(row[1])
                for row in self._read_hold_rows()}
    @property
    def holds(self):
        out = {self._proc_name(i): set() for i in self._process_indices()}
        for row in self._read_hold_rows():
            out[self._proc_name(row[1])].add(self._res_name(row[0]))
        return out
    @property
    def waits(self):
        out = {self._proc_name(i): set() for i in self._process_indices()}
        for row in self._read_wait_rows():
            out[self._proc_name(row[0])].add(self._proc_name(row[1]))
        return out

    # -- surface -----------------------------------------------------------
    def add_process(self, p):
        self._proc_index(p)
    def allocate(self, p, r):
        self.add_process(p)
        res_idx = self._res_index(r)
        if self._owner_index(res_idx) is not None:
            raise ValueError(f"{r} already held")
        with self.lock:
            # The holder stamp is the FieldClock reading the FieldLock
            # took on entry; it is stored in the holding's resident row.
            stamp = self.lock.holder_stamp()
            rows = self._read_hold_rows()
            rows.append([float(res_idx), float(self._proc_ids[p]), float(stamp)])
            self._sync_holds(rows)
            return stamp
    def request(self, p, r):
        self.add_process(p)
        res_idx = self._res_index(r)
        holder_idx = self._owner_index(res_idx)
        if holder_idx is None:
            return self.allocate(p, r)
        if holder_idx == self._proc_ids[p]:
            return None
        with self.lock:
            stamp = self.lock.holder_stamp()
            rows = self._read_wait_rows()
            edge = [float(self._proc_ids[p]), float(holder_idx), float(stamp)]
            if edge[:2] not in [row[:2] for row in rows]:
                rows.append(edge)
                self._sync_waits(rows)
        return None
    def release(self, p, r=None):
        self.add_process(p)
        proc_idx = self._proc_ids[p]
        with self.lock:
            rows = self._read_hold_rows()
            if r is None:
                rows = [row for row in rows if int(row[1]) != proc_idx]
            else:
                res_idx = self._res_index(r)
                rows = [row for row in rows
                        if not (int(row[0]) == res_idx and int(row[1]) == proc_idx)]
            self._sync_holds(rows)
            # Clear satisfied waits, judged on the resident holding rows:
            # a wait edge stands only while its holder still holds a
            # resource in the resident store (the reference surface's
            # effective rule; its _waiting_on placeholder reads nothing).
            holding_procs = {int(row[1]) for row in self._read_hold_rows()}
            wrows = [row for row in self._read_wait_rows()
                     if int(row[1]) in holding_procs]
            self._sync_waits(wrows)
    def _waiting_on(self, p, h):
        # True when a resident wait row carries the edge p -> h.
        if p not in self._proc_ids or h not in self._proc_ids:
            return False
        return any(int(row[0]) == self._proc_ids[p] and int(row[1]) == self._proc_ids[h]
                   for row in self._read_wait_rows())
    def wait_for(self):
        g = {self._proc_name(i): [] for i in self._process_indices()}
        for row in self._read_wait_rows():
            g[self._proc_name(row[0])].append(self._proc_name(row[1]))
        return {p: sorted(targets) for p, targets in g.items()}
    def holder_stamps(self):
        """Resource name -> holder stamp, read back from the resident rows."""
        return {self._res_name(row[0]): row[2] for row in self._read_hold_rows()}
    def acquisition_order(self):
        """Process names in acquisition order, judged by comparing the
        holder stamps (FieldClock readings) stored in the resident
        holding rows: pairs of stamps are ordered through the clock
        road's own elapsed and compare."""
        rows = self._read_hold_rows()
        if not rows:
            return []
        from functools import cmp_to_key
        ordered = sorted(rows, key=cmp_to_key(
            lambda a, b: compare(a[2], b[2]) if elapsed(a[2], b[2]) != 0 else -1))
        return [self._proc_name(row[1]) for row in ordered]
    def detect_cycle(self):
        # The traversal runs over the graph read back from the resident
        # wait rows (wait_for reads those rows on every call).
        g = self.wait_for(); visited = {}; stack = []
        def dfs(n):
            visited[n] = 1; stack.append(n)
            for m in g.get(n, []):
                if m not in visited:
                    r = dfs(m)
                    if r: return r
                elif visited.get(m) == 1:
                    return stack[stack.index(m):] + [m]
            stack.pop(); visited[n] = 2; return None
        for n in sorted(g):
            if n not in visited:
                r = dfs(n)
                if r: return r
        return []
    def is_deadlocked(self):
        return bool(self.detect_cycle())
    def recover(self, strategy="abort_last_in_cycle"):
        cyc = self.detect_cycle()
        if not cyc: return None
        victim = cyc[-2] if len(cyc) >= 2 else cyc[0]
        victim_idx = self._proc_ids[victim]
        with self.lock:
            held = sorted(self._res_name(row[0])
                          for row in self._holdings_of(victim_idx))
            self._sync_holds([row for row in self._read_hold_rows()
                              if int(row[1]) != victim_idx])
            self._sync_waits([row for row in self._read_wait_rows()
                              if int(row[0]) != victim_idx and int(row[1]) != victim_idx])
        return {"victim": victim, "released": held, "cycle": cyc}
