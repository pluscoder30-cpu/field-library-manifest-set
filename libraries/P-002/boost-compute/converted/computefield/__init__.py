import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""Boost.Compute core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied: SIL-07 value arrays — a DeviceVector's data lives as
rows in a ResidentArray in the holographic store, and every read,
mutation and algorithm reads the rows back from that resident form
and writes its result back into it; there is no plain list beside it.
SIL-12 scalar values — sizes, capacities, counts and reduction
results are carried as WaveScalars, read at their classical limit;
each numeric element likewise enters through a WaveScalar and is
read back through a WaveScalar from its resident row. SIL-04
thread/lock forms — command-queue ordering is carried by field
stamps (FieldStampQueue), never by arrival timing; SIL-05 —
context/device/queue identities drawn from the phi-ratio walk;
SIL-01 — the queue's order clock is the field clock.

Guest carriage, named exactly: non-numeric elements (for example the
string values in sort_by_key) cannot land in the numeric resident
form; they are carried by the handle their resident row produces and
read at that boundary. No judgement is made from the carriage alone —
existence, size, order and every algorithm result are read from the
resident rows. A plain Python list used as a copy destination is a
host guest list, written from values read out of the resident form.

Boundary, named exactly: the OpenCL device is upstream's machinery.
Devices, contexts and queues convert as their documented bookkeeping
surface; no OpenCL device, kernel launch or host GPU is claimed.
"""
import operator
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE
from sil04_thread_lock import FieldStampQueue
from sil05_rng_seed import PhiWalkRNG
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV

class Device:
    def __init__(self, name="compute-device", vendor="compute-vendor", device_type="gpu", global_memory_size=0):
        self._name=name; self._vendor=vendor; self._type=device_type
        self._gmem=WaveScalar(int(global_memory_size))  # SIL-12
        self.identity=PhiWalkRNG("boost-compute-device-"+name).random()  # SIL-05
    def name(self): return self._name
    def vendor(self): return self._vendor
    def type(self): return self._type
    def global_memory_size(self): return int(self._gmem.classical)
    def __eq__(self,o): return isinstance(o,Device) and (self._name,self._vendor,self._type)==(o._name,o._vendor,o._type)
    def __hash__(self): return hash((self._name,self._vendor,self._type))
    def __repr__(self): return f"Device({self._name!r})"

class Platform:
    def __init__(self, name="compute-platform", devices=None):
        self._name=name; self._devices=list(devices or [])
    def name(self): return self._name
    def devices(self): return list(self._devices)

_DEFAULT_DEVICE = Device()
_DEFAULT_PLATFORM = Platform(devices=[_DEFAULT_DEVICE])

class system:
    @staticmethod
    def default_device(): return _DEFAULT_DEVICE
    @staticmethod
    def devices(): return [_DEFAULT_DEVICE]
    @staticmethod
    def platforms(): return [_DEFAULT_PLATFORM]

def default_device(): return _DEFAULT_DEVICE

class Context:
    def __init__(self, devices=None):
        if devices is None: devices=[_DEFAULT_DEVICE]
        elif isinstance(devices, Device): devices=[devices]
        self._devices=list(devices)
        self.identity=PhiWalkRNG("boost-compute-context").random()  # SIL-05
    def get_device(self): return self._devices[0]
    def get_devices(self): return list(self._devices)
    def __eq__(self,o): return isinstance(o,Context) and self._devices==o._devices

class Event:
    def __init__(self, stamp=None): self._status="complete"; self.stamp=stamp
    def status(self): return self._status
    def wait(self): return None

class CommandQueue:
    """Bookkeeping in field form: ordering is carried by field stamps
    (SIL-04 FieldStampQueue on the field clock, SIL-01); each enqueued
    operation takes its stamp at put-time and runs in stamp order."""
    def __init__(self, context=None, device=None):
        self._ctx=context or Context(); self._device=device or self._ctx.get_device()
        self._clock=FieldClock()
        self._queue=FieldStampQueue(clock=FIELD_CLOCK_FINE)
        self._log=[]; self._stamps=[]; self._completed=WaveScalar(0)  # SIL-12
        self.identity=PhiWalkRNG("boost-compute-queue").random()  # SIL-05
    def context(self): return self._ctx
    def device(self): return self._device
    def enqueue(self, name, fn=None):
        holder={}
        def task():
            if fn is not None: fn()
            self._log.append(name); holder["done"]=True
        stamp=self._queue.put(task); self._stamps.append(stamp)
        while len(self._queue):
            self._queue.get()()
        self._completed=WaveScalar(int(self._completed.classical)+1)
        return Event(stamp=stamp)
    def flush(self): return None
    def finish(self): return int(self._completed.classical)
    def enqueued_count(self): return len(self._log)
    def log(self): return list(self._log)
    def stamps(self): return list(self._stamps)

class _Iter:
    def __init__(self, vec, idx): self.vec=vec; self.idx=idx
    def __eq__(self,o): return isinstance(o,_Iter) and self.vec is o.vec and self.idx==o.idx

# One element in the resident store, three resident values wide:
# handle, numeric magnitude (read through WaveScalar), value kind
# (1 = int, 2 = float, 3 = guest payload carried by handle).
_ROW=3
_INT=1.0; _FLOAT=2.0; _GUEST=3.0

class DeviceVector:
    """vector<T> in field form: the array data lives in a SIL-07
    ResidentArray in the holographic store — one three-wide row per
    element — read back on every access and rewritten on every
    mutation; size and capacity are SIL-12 WaveScalars."""
    def __init__(self, size_or_iterable=None, context=None, queue=None, value=None, **kw):
        if context is None and 'ctx' in kw: context=kw.pop('ctx')
        if kw: raise TypeError(f'unexpected keyword arguments: {sorted(kw)}')
        self._ctx=context or Context()
        self._arr=ResidentArray([])
        self._guest={}
        self._next_handle=1
        self._size=WaveScalar(0)
        self._capacity_wave=WaveScalar(0)
        if size_or_iterable is None: vals=[]
        elif isinstance(size_or_iterable, int): vals=[value if value is not None else 0]*size_or_iterable
        else: vals=list(size_or_iterable)
        self._sync([self._encode(v) for v in vals])
    # -- resident store -------------------------------------------------
    def _encode(self, v):
        handle=self._next_handle; self._next_handle+=1
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            # Guest row: phi^-1 stands in the magnitude slot, never
            # read; the payload itself is in the guest carriage by
            # the handle this resident row produces.
            self._guest[handle]=v
            return (float(handle), float(PHI_INV), _GUEST)
        w=WaveScalar(float(v))
        kind=_INT if isinstance(v, int) else _FLOAT
        return (float(handle), float(w.classical), kind)
    def _read_rows(self):
        flat=self._arr.to_list()
        return [tuple(flat[i:i+_ROW]) for i in range(0, len(flat), _ROW)]
    def _sync(self, rows):
        self._arr=ResidentArray([float(x) for row in rows for x in row])
        self._size=WaveScalar(len(rows))
        if len(rows)>int(self._capacity_wave.classical):
            self._capacity_wave=WaveScalar(len(rows))
    def _value_out(self, row):
        handle=int(row[0]); kind=row[2]
        if kind==_GUEST: return self._guest[handle]
        w=WaveScalar(row[1])
        return int(w.classical) if kind==_INT else w.classical
    def _drop_guest(self, row):
        if row[2]==_GUEST: self._guest.pop(int(row[0]), None)
    def resident(self): return self._arr
    # -- surface ---------------------------------------------------------
    def context(self): return self._ctx
    def size(self): return int(self._size.classical)
    def empty(self): return int(self._size.classical)==0
    def capacity(self): return int(self._capacity_wave.classical)
    def reserve(self, n):
        if int(n)>int(self._capacity_wave.classical): self._capacity_wave=WaveScalar(int(n))
    def resize(self, n, value=None):
        n=int(n); rows=self._read_rows()
        if n<len(rows):
            for row in rows[n:]: self._drop_guest(row)
            rows=rows[:n]
        else:
            rows=rows+[self._encode(value if value is not None else 0) for _ in range(n-len(rows))]
        self._sync(rows)
    def clear(self):
        for row in self._read_rows(): self._drop_guest(row)
        self._sync([])
    def push_back(self, v):
        rows=self._read_rows(); rows.append(self._encode(v)); self._sync(rows)
    def pop_back(self):
        rows=self._read_rows(); row=rows.pop(); value=self._value_out(row); self._drop_guest(row); self._sync(rows); return value
    def insert(self, index, v):
        rows=self._read_rows(); rows.insert(int(index), self._encode(v)); self._sync(rows)
    def erase(self, index):
        rows=self._read_rows(); row=rows.pop(int(index)); value=self._value_out(row); self._drop_guest(row); self._sync(rows); return value
    def assign(self, iterable):
        for row in self._read_rows(): self._drop_guest(row)
        self._sync([self._encode(v) for v in list(iterable)])
    def swap(self, other):
        self._arr, other._arr = other._arr, self._arr
        self._guest, other._guest = other._guest, self._guest
        self._next_handle, other._next_handle = other._next_handle, self._next_handle
        self._size=WaveScalar(len(self._read_rows())); other._size=WaveScalar(len(other._read_rows()))
        for vec in (self, other):
            if len(vec._read_rows())>int(vec._capacity_wave.classical):
                vec._capacity_wave=WaveScalar(len(vec._read_rows()))
    def front(self): return self._value_out(self._read_rows()[0])
    def back(self): return self._value_out(self._read_rows()[-1])
    def begin(self): return _Iter(self, 0)
    def end(self): return _Iter(self, int(self._size.classical))
    def to_list(self): return [self._value_out(row) for row in self._read_rows()]
    def __len__(self): return int(self._size.classical)
    def __iter__(self): return iter(self.to_list())
    def __getitem__(self, i):
        rows=self._read_rows()
        if isinstance(i, slice): return [self._value_out(row) for row in rows[i]]
        return self._value_out(rows[i])
    def __setitem__(self, i, v):
        rows=self._read_rows(); old=rows[int(i)]; self._drop_guest(old); rows[int(i)]=self._encode(v); self._sync(rows)
    def __eq__(self,o):
        if isinstance(o, DeviceVector): return self.to_list()==o.to_list()
        if isinstance(o, list): return self.to_list()==o
        return NotImplemented

vector = DeviceVector

def _vals(x):
    if isinstance(x, DeviceVector): return x.to_list()
    return list(x)

def _write(dest, vals):
    if isinstance(dest, DeviceVector): dest.assign(vals)
    elif isinstance(dest, list): dest[:]=list(vals)
    else: raise TypeError("destination must be a DeviceVector or list")
    return dest

def _run(queue, name, fn):
    if queue is not None: return queue.enqueue(name, fn)
    fn(); return Event()

def _wave_result(v):
    """A numeric algorithm result read back through a WaveScalar."""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        w=WaveScalar(float(v))
        return int(w.classical) if isinstance(v, int) else w.classical
    return v

def copy(source, dest, queue=None):
    vals=_vals(source); _run(queue, "copy", lambda: _write(dest, vals)); return dest

def copy_n(source, n, dest, queue=None):
    vals=_vals(source)[:int(n)]; _run(queue, "copy_n", lambda: _write(dest, vals)); return dest

def fill(vec, value, queue=None):
    def op(): vec.assign([value]*vec.size())
    _run(queue, "fill", op); return vec

def fill_n(vec, n, value, queue=None):
    def op():
        vals=vec.to_list()
        for i in range(min(int(n), len(vals))): vals[i]=value
        vec.assign(vals)
    _run(queue, "fill_n", op); return vec

def transform(source, dest, fn, queue=None):
    vals=[fn(v) for v in _vals(source)]; _run(queue, "transform", lambda: _write(dest, vals)); return dest

def reduce(vec, queue=None, op=None):
    op=op or operator.add
    def fold():
        vals=_vals(vec)
        if not vals: return 0
        acc=vals[0]
        for v in vals[1:]: acc=op(acc, v)
        return acc
    result={}
    _run(queue, "reduce", lambda: result.setdefault("v", fold()))
    return _wave_result(result["v"])

def accumulate(vec, init, queue=None, op=None):
    op=op or operator.add; result={}
    def fold():
        acc=init
        for v in _vals(vec): acc=op(acc, v)
        return acc
    _run(queue, "accumulate", lambda: result.setdefault("v", fold()))
    return _wave_result(result["v"])

def sort(vec, queue=None, reverse=False):
    def op(): vec.assign(sorted(vec.to_list(), reverse=reverse))
    _run(queue, "sort", op); return vec

def sort_by_key(keys, values, queue=None):
    def op():
        pairs=sorted(zip(keys.to_list(), values.to_list()), key=lambda p: p[0])
        keys.assign([p[0] for p in pairs]); values.assign([p[1] for p in pairs])
    _run(queue, "sort_by_key", op); return keys

def count(vec, value, queue=None):
    result={}; _run(queue, "count", lambda: result.setdefault("v", _vals(vec).count(value)))
    return int(WaveScalar(result["v"]).classical)

def count_if(vec, pred, queue=None):
    result={}; _run(queue, "count_if", lambda: result.setdefault("v", sum(1 for v in _vals(vec) if pred(v))))
    return int(WaveScalar(result["v"]).classical)

def is_sorted(vec, queue=None):
    vals=_vals(vec); return vals==sorted(vals)

def reverse(vec, queue=None):
    def op(): vec.assign(list(reversed(vec.to_list())))
    _run(queue, "reverse", op); return vec
