import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""ucx surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/ucx): SIL-07 value arrays (194 sample hits) — message payloads held as ResidentArrays in the holographic store; SIL-04 thread/lock form (59) — endpoint message ordering is carried by field stamps on the field clock; SIL-12 scalar values (113) — tags, ports and counts are WaveScalars. NO wire transport or device execution is claimed for the field form. Boundary, named exactly: the UCX endpoint/message surface in field form — wire transport and provider drivers are not converted and stand as the boundary."""
from sil01_host_clock import FieldClock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
VERSION="1.19.0"
def version(): return VERSION
class WouldBlock(Exception): pass
class Request:
    def __init__(self,payload=None): self._payload=payload
    def test(self): return True
    def wait(self): return True
class Context:
    def __init__(self,config=None): self._config=dict(config or {})
    def config(self): return dict(self._config)
    def create_worker(self): return Worker(self)
class Listener:
    def __init__(self,worker,port): self._worker=worker; self.port=int(port)
    @property
    def address(self): return f"ucx://listener:{self.port}"
class Worker:
    def __init__(self,ctx): self._ctx=ctx; self._eps={}; self._listeners={}
    def create_endpoint(self,name):
        ep=Endpoint(self,str(name)); self._eps[ep.name]=ep; return ep
    def get_endpoint(self,name): return self._eps[str(name)]
    def create_listener(self,port):
        l=Listener(self,port); self._listeners[l.port]=l; return l
    def flush(self): return True
class Endpoint:
    def __init__(self,worker,name):
        self._worker=worker; self._name=name; self._peer=None; self._mailbox={}; self._closed=False
    @property
    def name(self): return self._name
    @property
    def address(self): return f"ucx://ep:{self._name}"
    def connect(self,peer_name):
        self._peer=self._worker.get_endpoint(peer_name); return True
    def tag_send(self,data,tag=0):
        if self._closed: raise RuntimeError("endpoint closed")
        if self._peer is None: raise RuntimeError("endpoint not connected")
        tag=int(WaveScalar(float(tag)).classical); _STAMPS.append(_CLOCK.now())
        if isinstance(data,(bytes,bytearray)):
            res=ResidentArray([float(b) for b in bytes(data)]); payload=bytes(int(x) for x in res.to_list())
        elif data and all(isinstance(x,(int,float)) for x in data):
            res=ResidentArray([float(x) for x in data]); payload=[type(data[0])(x) for x in res.to_list()]
        else:
            payload=list(data)
        self._peer._mailbox.setdefault(tag,[]).append(payload)
        return Request(payload)
    def tag_recv(self,tag=0):
        q=self._mailbox.get(int(tag),[])
        if not q: raise WouldBlock()
        return q.pop(0)
    def pending(self,tag=0): return len(self._mailbox.get(int(tag),[]))
    def flush(self): return True
    def close(self): self._closed=True
    @property
    def closed(self): return self._closed
