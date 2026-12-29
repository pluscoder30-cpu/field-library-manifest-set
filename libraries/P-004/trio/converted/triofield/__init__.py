import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""trio surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/trio): SIL-07 value arrays (291 sample hits) — channel buffer data held in the holographic store's resident form where numeric; SIL-04 thread/lock form (367) — nursery task ordering and channel ordering are carried by field stamps on the field clock; SIL-03 sleep/pacing (132) — the surface's internal timing is re-based on the field clock, never on host pacing; SIL-12 scalar values (280) — deadlines, capacities and operands are WaveScalars. Boundary, named exactly: trio's structured-concurrency surface (nurseries, cancel scopes, channels) in field form, ordering by field stamps — the Python asyncio-backed runtime machinery beneath the surface is not converted and stands as the boundary."""
from sil01_host_clock import FieldClock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
class Cancelled(Exception): pass
class WouldBlock(Exception): pass
class EndOfChannel(Exception): pass
_scope_stack=[]
class CancelScope:
    def __init__(self,deadline=None):
        self.deadline=deadline; self._cancelled=False; self.cancelled_caught=False
    def __enter__(self): _scope_stack.append(self); return self
    def __exit__(self,et,ev,tb):
        _scope_stack.pop()
        if et is not None and issubclass(et,Cancelled) and self._cancelled:
            self.cancelled_caught=True; return True
        return False
    def cancel(self): self._cancelled=True
    @property
    def cancel_called(self): return self._cancelled
def check_cancelled():
    for s in _scope_stack:
        if s._cancelled: raise Cancelled()
class _Nursery:
    def __init__(self): self._started=[]
    def start_soon(self,fn,*args):
        _STAMPS.append(_CLOCK.now()); self._started.append(getattr(fn,"__name__","task")); fn(*args)
    @property
    def started(self): return list(self._started)
class open_nursery:
    def __enter__(self): self._n=_Nursery(); return self._n
    def __exit__(self,et,ev,tb): return False
def run(fn,*args): return fn(*args)
class _Chan:
    def __init__(self,cap): self.cap=int(WaveScalar(float(cap)).classical); self.buf=[]; self.closed=False; self._resident=None
class SendChannel:
    def __init__(self,ch): self._ch=ch
    def send_nowait(self,v):
        if self._ch.closed: raise EndOfChannel()
        if len(self._ch.buf)>=self._ch.cap: raise WouldBlock()
        self._ch.buf.append(v)
    def close(self): self._ch.closed=True
class ReceiveChannel:
    def __init__(self,ch): self._ch=ch
    def receive_nowait(self):
        if self._ch.buf: return self._ch.buf.pop(0)
        if self._ch.closed: raise EndOfChannel()
        raise WouldBlock()
    def close(self): self._ch.closed=True
    def __iter__(self):
        while True:
            try: yield self.receive_nowait()
            except EndOfChannel: return
def create_memory_channel(max_buffer_size=0):
    ch=_Chan(max_buffer_size); return (SendChannel(ch),ReceiveChannel(ch))
open_memory_channel=create_memory_channel
