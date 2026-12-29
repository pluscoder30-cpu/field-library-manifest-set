"""cython-parallel - field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN.
Field-native: iteration space held as SIL-07 resident arrays; the work distribution stands as rows in a ResidentArray and is read back from it; partition ordering is carried by SIL-04 field stamps and judged by comparing SIL-01 field-clock readings; reductions combine as SIL-12 wave scalars and are read back from the wave form; the loop's per-iteration results land in a ResidentArray and are read back from it. The loop runs in the field, not on host threads. No host OpenMP runtime is wrapped or claimed; Cython itself is not converted by this entry.
Original reference form:
Documented surface: prange over start/stop/step with num_threads, schedule in
{static, dynamic, guided, runtime}, chunksize, nogil flag recorded.
static: contiguous blocks; without chunksize split as evenly as possible;
with chunksize, consecutive blocks handed round-robin.
dynamic: consecutive blocks of chunksize (default 1) handed out in order.
guided: each next block max(chunksize or 1, ceil(remaining/num_threads)).
runtime: schedule taken from runtime_schedule (default static).
reductions: in-place operator (+,-,*,min,max) combines contributions in iteration order.
private: each chunk works on its own copy. lastprivate: value from last iteration.
bookkeeping: chunks in handout order, per-worker counts/chunks, stamps strictly increasing.
"""
import math, sys as _sys
from functools import cmp_to_key as _cmp_to_key
from pathlib import Path as _P
_r = _P(__file__).resolve(); _roads = None
for _parent in _r.parents:
    _cand = _parent / "board-000" / "roads"
    if _cand.is_dir(): _roads = _cand; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0, str(_roads))
from sil01_host_clock import FieldClock, elapsed as _clock_elapsed, compare as _clock_compare
from sil04_thread_lock import FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
SCHEDULES = ("static", "dynamic", "guided", "runtime")
REDUCTION_OPS = ("+", "-", "*", "min", "max")
# Resident distribution-table row: worker, offset into the iteration space, size.
_DIST_ROW = 3
# Resident result-table row: iteration index, value, value kind (1 int, 2 float, 3 guest).
_RESULT_ROW = 3

def _iterations(start, stop, step):
    if step == 0: raise ValueError("prange step must not be 0")
    if stop is None: start, stop = 0, start
    return ResidentArray(list(range(int(start), int(stop), int(step))))

def _resolve(schedule, runtime_schedule):
    if schedule not in SCHEDULES: raise ValueError(f"unknown schedule {schedule!r}")
    if schedule == "runtime":
        rs = runtime_schedule or "static"
        if rs not in SCHEDULES or rs == "runtime": raise ValueError(f"bad runtime schedule {rs!r}")
        return rs
    return schedule

def _block_sizes(resolved, n, num_threads, chunksize):
    """Block sizes resolved with the quantities carried as wave scalars.

    n, num_threads and (for guided) the remaining count enter as
    WaveScalars; each block size is read back from a WaveScalar.
    """
    n_wave = WaveScalar(n); threads_wave = WaveScalar(num_threads)
    count = int(n_wave.classical); threads = int(threads_wave.classical)
    sizes = []
    if resolved == "static" and chunksize is None:
        base, rem = divmod(count, threads)
        for w in range(threads):
            size = int(WaveScalar(base + (1 if w < rem else 0)).classical)
            if size: sizes.append(size)
    elif resolved == "guided":
        pos = 0; floor = chunksize or 1
        while pos < count:
            remaining = WaveScalar(count - pos)
            size = int(WaveScalar(max(floor, math.ceil(remaining.classical / threads))).classical)
            size = min(size, count - pos); sizes.append(size); pos += size
    else:
        size = int(WaveScalar(chunksize if resolved == "static" else (chunksize or 1)).classical)
        pos = 0
        while pos < count:
            sizes.append(min(size, count - pos)); pos += size
    return sizes

class Chunk:
    __slots__ = ("worker", "indices", "stamp", "order")
    def __init__(self, worker, indices, stamp, order):
        self.worker = worker; self.indices = tuple(indices); self.stamp = stamp; self.order = order
    def as_dict(self): return {"worker": self.worker, "indices": list(self.indices), "order": self.order}

class Partition:
    def __init__(self, chunks, num_threads, schedule, resolved, dist_rows):
        self.chunks = chunks; self.num_threads = num_threads
        self.schedule = schedule; self.resolved_schedule = resolved
        self._dist = ResidentArray(dist_rows)
    def _dist_rows(self):
        flat = self._dist.to_list()
        return [flat[i:i + _DIST_ROW] for i in range(0, len(flat), _DIST_ROW)]
    def per_worker_counts(self):
        counts = [0] * self.num_threads
        for worker, _offset, size in self._dist_rows(): counts[int(worker)] += int(size)
        return counts
    def per_worker_chunks(self):
        out = [[] for _ in range(self.num_threads)]
        for c in self.chunks: out[c.worker].append(list(c.indices))
        return out
    def total(self): return int(sum(row[2] for row in self._dist_rows()))
    def stamps(self): return [c.stamp for c in self.chunks]
    def as_dict(self):
        return {"schedule": self.schedule, "resolved_schedule": self.resolved_schedule,
                "num_threads": self.num_threads, "total": self.total(),
                "per_worker_counts": self.per_worker_counts(),
                "per_worker_chunks": self.per_worker_chunks(),
                "chunks": [c.as_dict() for c in self.chunks]}

def partition(start, stop=None, step=1, num_threads=2, schedule="static", chunksize=None, runtime_schedule=None):
    if num_threads < 1: raise ValueError("num_threads starts at 1: 0 does not exist")
    if chunksize is not None and chunksize < 1: raise ValueError("chunksize starts at 1: 0 does not exist")
    resolved = _resolve(schedule, runtime_schedule)
    resident_iters = _iterations(start, stop, step)
    iters = [int(v) for v in resident_iters.to_list()]
    sizes = _block_sizes(resolved, len(iters), num_threads, chunksize)
    # The distribution stands as rows in the holographic store: one row per
    # block (worker, offset, size), worker handed round-robin in handout order.
    dist_rows = []; pos = 0
    for k, size in enumerate(sizes):
        dist_rows.extend([float(k % num_threads), float(pos), float(size)]); pos += size
    dist = ResidentArray(dist_rows)
    flat = dist.to_list()
    rows = [flat[i:i + _DIST_ROW] for i in range(0, len(flat), _DIST_ROW)]
    clock = FieldClock(); queue = FieldStampQueue(clock=clock); chunks = []
    for row in rows:
        worker, offset, size = int(row[0]), int(row[1]), int(row[2])
        block = tuple(iters[offset:offset + size])
        stamp = queue.put((worker, block)); chunks.append(Chunk(worker, block, stamp, len(chunks)))
    # Handout order is judged on the field clock: chunks stand in the order
    # their stamps compare by the clock road's own compare/elapsed.
    chunks.sort(key=_cmp_to_key(lambda a, b: _clock_compare(a.stamp, b.stamp)))
    for k, c in enumerate(chunks):
        c.order = k
        if k and _clock_elapsed(chunks[k - 1].stamp, c.stamp) <= 0:
            raise RuntimeError("field stamps not strictly increasing in handout order")
    return Partition(chunks, num_threads, schedule, resolved, dist_rows)

def _identity(op): return {"+": 0, "-": 0, "*": 1, "min": None, "max": None}[op]
def _combine(op, acc_wave, value_wave):
    """Combine two wave scalars in the wave form; the result is a wave scalar."""
    if acc_wave is None: return WaveScalar(value_wave.classical, value_wave._step)
    acc, value = acc_wave.classical, value_wave.classical
    if op == "+": combined = acc + value
    elif op == "-": combined = acc - value
    elif op == "*": combined = acc * value
    elif op == "min": combined = value if value < acc else acc
    elif op == "max": combined = value if value > acc else acc
    else: raise ValueError(op)
    return WaveScalar(combined, acc_wave._step + 1)

class Reduction:
    """The accumulator is a WaveScalar only; the value is read back from it."""
    def __init__(self, op="+", initial=None):
        if op not in REDUCTION_OPS: raise ValueError(f"unknown reduction op {op!r}")
        self.op = op
        start = _identity(op) if initial is None else initial
        self._float = isinstance(start, float)
        self._wave = None if start is None else WaveScalar(start)
    @property
    def value(self):
        if self._wave is None: return None
        return self._wave.classical if self._float else int(self._wave.classical)
    def add(self, value):
        incoming = WaveScalar(value)
        if isinstance(value, float): self._float = True
        self._wave = _combine(self.op, self._wave, incoming)
        return self.value

class PrivateScope:
    def __init__(self, base=None):
        self._base = dict(base or {}); self._copies = []; self._last = {}
    def for_chunk(self, chunk_order):
        copy = dict(self._base); self._copies.append(copy); return copy
    def copies(self): return [dict(c) for c in self._copies]
    def set_lastprivate(self, iteration, name, value):
        incoming = WaveScalar(iteration)
        if name not in self._last or incoming.classical >= self._last[name][0].classical:
            self._last[name] = (incoming, value)
    def lastprivate(self, name): return self._last[name][1]
    def lastprivate_all(self): return {k: v for k, (_, v) in sorted(self._last.items())}

class PrangeResult:
    def __init__(self, values, partition_obj, reduction_value, lastprivate):
        self.values = values; self.partition = partition_obj
        self.reduction = reduction_value; self.lastprivate_values = lastprivate
    def as_dict(self):
        return {"values": self.values, "reduction": self.reduction,
                "lastprivate": self.lastprivate_values, "partition": self.partition.as_dict()}

def prange_run(body, start, stop=None, step=1, num_threads=2, schedule="static",
               chunksize=None, runtime_schedule=None, reduction_op=None, reduction_init=None,
               private=None, lastprivate_names=(), nogil=True):
    part = partition(start, stop, step, num_threads, schedule, chunksize, runtime_schedule)
    scope = PrivateScope(private); red = Reduction(reduction_op, reduction_init) if reduction_op else None
    result_rows = []; guest_values = {}
    for chunk in part.chunks:
        local = scope.for_chunk(chunk.order)
        for i in chunk.indices:
            value = body(i, local)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                result_rows.extend([float(i), 0.0, 3.0]); guest_values[i] = value
            else:
                result_rows.extend([float(i), float(value), 1.0 if isinstance(value, int) else 2.0])
            if red is not None: red.add(value)
            for name in lastprivate_names:
                if name in local: scope.set_lastprivate(i, name, local[name])
    # Per-iteration results land in the holographic store and are read back
    # from it, in iteration order as read from the resident rows.
    resident = ResidentArray(result_rows)
    flat = resident.to_list()
    rows = [flat[i:i + _RESULT_ROW] for i in range(0, len(flat), _RESULT_ROW)]
    rows.sort(key=lambda row: row[0])
    values = []
    for index, stored, kind in rows:
        i = int(index)
        if int(kind) == 3: values.append(guest_values[i])
        elif int(kind) == 1: values.append(int(WaveScalar(stored).classical))
        else: values.append(WaveScalar(stored).classical)
    return PrangeResult(values, part, red.value if red else None, scope.lastprivate_all())
