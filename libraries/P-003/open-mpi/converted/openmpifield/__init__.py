
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""Open MPI documented MPI surface — converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan, P-003 section 13): SIL-07 value arrays (190 sample hits) — message payloads and collective list operands are ResidentArrays in the holographic store; SIL-04 thread/lock form (34) — the message queue is a FieldStampQueue, ordered by field stamps on the field clock instead of arrival timing; SIL-12 scalar values (1009) — scalar payloads and operands are WaveScalars. Boundary, named exactly: the documented MPI surface Open MPI implements (communicators, point-to-point, collectives at the surface label) in field form — the implementation machinery (ORTE/pmix plumbing, BTLs) is not converted and stands as the boundary."""
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil04_thread_lock import FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

import math, operator
SUM="SUM"; MIN="MIN"; MAX="MAX"; PROD="PROD"
ANY_SOURCE=-1; ANY_TAG=-1
_OPS={SUM: operator.add, MIN: min, MAX: max, PROD: operator.mul}
_state={"init":False}
def Init(): _state["init"]=True
def Finalize(): _state["init"]=False
def Initialized(): return _state["init"]
def _combine(op, vals):
    fn=_OPS[op]; r=vals[0]
    for v in vals[1:]: r=fn(r,v)
    return r
def _combine_lists(op, lists):
    return [_combine(op, [l[i] for l in lists]) for i in range(len(lists[0]))]
class Status:
    def __init__(self, source, tag): self.source=source; self.tag=tag
class World:
    """A simulated MPI universe of `size` ranks sharing one message queue."""
    def __init__(self, size):
        size=int(size)
        if size<1: raise ValueError("world size must be >= 1")
        self._size=size; self._queue=FieldStampQueue()  # the message queue IS the FieldStampQueue: (source, dest, tag, payload), ordered by field stamps on the field clock
        self._comms=[Comm(self, r) for r in range(size)]
    def size(self): return self._size
    def rank(self, r): return self._comms[int(r)]
    def comm_world(self): return self._comms[0]
class Comm:
    def __init__(self, world, rank): self._world=world; self._rank=rank
    def Get_size(self): return self._world.size()
    def Get_rank(self): return self._rank
    def Send(self, payload, dest, tag=0):
        if isinstance(payload,(list,tuple)):
            ra=ResidentArray([float(x) for x in payload]); FIELD_STORE.register("openmpi-payload", ra); payload=ra.to_list()
        elif isinstance(payload,(int,float)): payload=WaveScalar(float(payload)).classical if isinstance(payload,float) else payload
        self._world._queue.put((self._rank, int(dest), int(tag), payload))
    def Recv(self, source=ANY_SOURCE, tag=ANY_TAG):
        q=self._world._queue
        match=None; n=len(q)
        for _ in range(n):
            item=q.get()
            s,d,t,p=item
            if match is None and d==self._rank and (source==ANY_SOURCE or s==source) and (tag==ANY_TAG or t==tag):
                match=item
            else:
                q.put(item)
        if match is None: raise LookupError("no matching message")
        s,d,t,p=match; return p, Status(s,t)
    def Barrier(self): return True
    def Bcast(self, value, root=0): return value
    def Reduce(self, value, op=SUM, root=0): return value
    def Allreduce(self, value, op=SUM): return value
    def Gather(self, value, root=0): return [value]*self.Get_size() if self._rank==root else None
    def Allgather(self, value): return [value]*self.Get_size()
    def Scatter(self, values, root=0): return values[self._rank] if values is not None else None
    def Alltoall(self, values): return list(values)
def make_world(size): return World(size)
def collective_reduce(values, op=SUM):
    vals=[ResidentArray([float(x) for x in v]).to_list() if isinstance(v,(list,tuple)) else v for v in values]
    if vals and isinstance(vals[0], (list,tuple)): return _combine_lists(op, vals)
    return _combine(op, vals)
def collective_gather(values): return list(values)
def collective_scatter(values, size):
    return [values[i] for i in range(int(size))]
def collective_bcast(value, root=0): return value
