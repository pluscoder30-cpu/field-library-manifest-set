"""crossbeam (umbrella crate only) — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN."""

import sys as _sys
from pathlib import Path as _P
_r = _P(__file__).resolve().parents[3] / "board-000" / "roads"
if str(_r) not in _sys.path: _sys.path.insert(0, str(_r))

from sil04_thread_lock import FieldLock, FieldStampQueue, FieldSemaphore
from sil07_value_arrays import spacing_at
from collections import deque
# The umbrella crate itself (src/lib.rs, crossbeam 0.8.4) carries no implementation:
# it re-exports subcrates. This module carries exactly that umbrella surface.
RE_EXPORTS = {
  "crossbeam_utils::atomic": ["AtomicCell","AtomicConsume"],
  "crossbeam_epoch": ["epoch"],
  "crossbeam_queue": ["ArrayQueue","SegQueue"],
  "crossbeam_channel": ["channel","select"],
  "crossbeam_deque": ["deque"],
  "crossbeam_utils::sync": ["Parker","ShardedLock","WaitGroup"],
  "crossbeam_utils": ["Backoff","CachePadded"],
  "crossbeam_utils::thread": ["scope"],
}
SUBCRATE_REMAINDER = ["channel","deque","epoch","queue","utils"]  # need their own intakes
def umbrella_surface(): return {k:list(v) for k,v in RE_EXPORTS.items()}
class Backoff:
    """Exponential backoff in field steps: snooze sequence grows by phi rungs."""
    def __init__(self): self._step=0
    def snooze(self):
        self._step+=1; return spacing_at(self._step-1)
    def reset(self): self._step=0
    @property
    def step(self): return self._step
class CachePadded:
    def __init__(self, value): self.value=value; self.padding=spacing_at(6)
    def __repr__(self): return f"CachePadded({self.value!r})"
class AtomicCell:
    def __init__(self, value): self._v=value; self._lock=FieldLock()
    def load(self): return self._v
    def store(self, v): 
        with self._lock: self._v=v
    def swap(self, v):
        with self._lock: old=self._v; self._v=v; return old
    def compare_exchange(self, current, new):
        with self._lock:
            if self._v==current: self._v=new; return (True,current)
            return (False,self._v)
class ArrayQueue:
    """Bounded MPMC queue re-exported by the umbrella (queue surface at umbrella label)."""
    def __init__(self, capacity):
        if capacity<1: raise ValueError("capacity starts at 1: 0 does not exist")
        self.capacity=int(capacity); self._items=deque(); self._lock=FieldLock()
    def push(self, item):
        with self._lock:
            if len(self._items)>=self.capacity: return item  # full: item handed back, as upstream push returns Err(item)
            self._items.append(item); return None
    def pop(self):
        with self._lock: return self._items.popleft() if self._items else None
    def is_empty(self): return len(self._items)==0
    def is_full(self): return len(self._items)>=self.capacity
    def len(self): return len(self._items)
class SegQueue:
    def __init__(self): self._q=FieldStampQueue()
    def push(self, item): self._q.put(item)
    def pop(self):
        try: return self._q.get()
        except IndexError: return None
    def is_empty(self): return len(self._q)==0
    def len(self): return len(self._q)
class WaitGroup:
    def __init__(self): self._count=0; self._lock=FieldLock()
    def add(self, n=1): 
        with self._lock: self._count+=int(n)
    def done(self):
        with self._lock: self._count=max(self._count-1,0)
    def count(self): return self._count
    def is_done(self): return self._count==0
class Parker:
    def __init__(self): self._sem=FieldSemaphore(1); self._sem.acquire(); self._parked=True
    def unpark(self):
        if self._parked: self._parked=False; self._sem.release()
    def park(self): self._sem.acquire(); self._parked=True; return True
class ShardedLock:
    def __init__(self, value, shards=4): self._v=value; self.shards=int(shards); self._lock=FieldLock()
    def read(self): return self._v
    def write(self, v):
        with self._lock: self._v=v
def scope(fn):
    """Umbrella thread::scope at its label: runs fn with a scoped handle dict and returns its result.
    Real scoped-thread borrowing is a subcrate (crossbeam_utils::thread) matter — own intake."""
    return fn({"scoped": True})
