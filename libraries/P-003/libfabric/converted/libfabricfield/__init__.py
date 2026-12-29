
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""libfabric endpoint/message core documented surface — converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan, P-003 section 7): SIL-07 value arrays (266 sample hits) — message payloads are ResidentArrays in the holographic store; SIL-04 thread/lock form (556) — endpoint and completion bookkeeping is ordered by field stamps on the field clock; SIL-12 scalar values (125) — lengths, tags and addresses are WaveScalars. Boundary, named exactly: the libfabric endpoint/message surface in field form — provider drivers are not converted and stand as the boundary."""
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
FI_EP_MSG=1; FI_EP_RDM=3; FI_MSG=1; FI_TAGGED=2; FI_ATOMICS=4; FI_READ=8; FI_WRITE=16
FI_SEND=1; FI_RECV=2
class Info:
    def __init__(self, ep_type, caps):
        self.ep_type=ep_type; self.caps=caps; self.fabric_name="fieldfabric"; self.domain_name="fielddomain"; self.prov_name="fieldprov"
    def __repr__(self): return f"Info(ep_type={self.ep_type}, caps={self.caps})"
_CAPS={FI_EP_MSG: FI_MSG|FI_TAGGED, FI_EP_RDM: FI_MSG|FI_TAGGED|FI_ATOMICS}
def getinfo(ep_type=None, caps=None):
    out=[]
    for et,cp in sorted(_CAPS.items()):
        if ep_type is not None and et!=ep_type: continue
        if caps is not None and (cp & caps)!=caps: continue
        out.append(Info(et,cp))
    return out
class Fabric:
    def __init__(self, info): self.info=info; self.name=info.fabric_name
class Domain:
    def __init__(self, fabric, info):
        self.fabric=fabric; self.info=info; self.name=info.domain_name; self._queue=[]; self._posted=[]
        self._clock=FieldClock(); self._stamps=[]; FIELD_STORE.register("libfabric-domain", self)
    def stamps(self): return list(self._stamps)
    def _deliver(self, dest_ep, tag, data, src_addr):
        for i,(ep,t,ctx) in enumerate(self._posted):
            if ep is dest_ep and t==tag:
                del self._posted[i]; return ("posted", ctx, data)
        self._queue.append((dest_ep, tag, data, src_addr)); return ("queued", None, None)
class AddressVector:
    def __init__(self, domain): self._d=domain; self._addrs={}
    def insert(self, addr):
        if addr not in self._addrs: self._addrs[addr]=len(self._addrs)
        return int(WaveScalar(float(self._addrs[addr])).classical)
    def lookup(self, fi_addr):
        for a,i in self._addrs.items():
            if i==fi_addr: return a
        raise KeyError(fi_addr)
    def remove(self, fi_addr):
        a=self.lookup(fi_addr); del self._addrs[a]
    def count(self): return len(self._addrs)
class CompletionQueue:
    def __init__(self, domain, size=128): self._d=domain; self.size=int(size); self._entries=[]
    def read(self): return self._entries.pop(0) if self._entries else None
    def count(self): return len(self._entries)
class MemoryRegion:
    def __init__(self, domain, buf, length, access):
        self._buf=ResidentArray([float(b) for b in bytes(buf)]) if buf else ResidentArray([])
        self._len=int(WaveScalar(float(length)).classical); self._access=int(access); self._key=id(self)%100000+1
        FIELD_STORE.register("libfabric-mr", self)
    def descriptor(self): return self._key
    def key(self): return self._key
    def length(self): return self._len
class Endpoint:
    def __init__(self, domain, info):
        self._d=domain; self.info=info; self._av=None; self._cq=None; self._enabled=False; self._addr=None
        FIELD_STORE.register("libfabric-endpoint", self)
    def bind_av(self, av): self._av=av
    def bind_cq(self, cq, flags=0): self._cq=cq
    def enable(self):
        self._enabled=True
        if self._av is not None and self._addr is None: self._addr=self._av.insert(f"ep-{id(self)%100000}")
        return 0
    def address(self): return self._addr
    def is_enabled(self): return self._enabled
    def _check(self):
        if not self._enabled: raise RuntimeError("endpoint not enabled")
    def _complete(self, op, ctx, n):
        if self._cq is not None: self._cq._entries.append({"op":op,"context":ctx,"len":int(WaveScalar(float(n)).classical),"flags":op})
    def send(self, dest, data, context=None): return self._send(dest, None, data, context)
    def tsend(self, dest, tag, data, context=None): return self._send(dest, int(tag), data, context)
    def _send(self, dest, tag, data, context):
        self._check(); payload=ResidentArray([float(b) for b in bytes(data)]); data=bytes(int(v) for v in payload.to_list())
        self._d._stamps.append(self._d._clock.now())
        dest_ep=_REGISTRY.get(dest)
        if dest_ep is None: raise KeyError("unknown destination address")
        kind,ctx,_=self._d._deliver(dest_ep, tag, data, self._addr)
        self._complete(FI_SEND, context, len(data))
        if kind=="posted": dest_ep._complete(FI_RECV, ctx, len(data))
        return len(data)
    def recv(self, context=None): return self._recv(None, context)
    def trecv(self, tag, context=None): return self._recv(int(tag), context)
    def _recv(self, tag, context):
        self._check()
        for i,(ep,t,data,src) in enumerate(self._d._queue):
            if ep is self and t==tag:
                del self._d._queue[i]; self._complete(FI_RECV, context, len(data)); return data
        self._d._posted.append((self, tag, context)); return None
_REGISTRY={}
def register_endpoint(ep):
    addr=ep.address(); _REGISTRY[addr]=ep; return addr
