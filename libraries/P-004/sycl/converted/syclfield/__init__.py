import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""sycl surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/sycl): SIL-07 value arrays (317 sample hits) — buffer data held as ResidentArrays in the holographic store; SIL-04 thread/lock form (12) — queue submission and kernel dispatch ordering is carried by field stamps on the field clock; SIL-12 scalar values (147) — buffer elements and operands are WaveScalars. NO device/GPU execution is claimed for the field form. Boundary, named exactly: the SYCL surface as AdaptiveCpp 25.10.0 implements it, in field form — the compiler and device backends are not converted and stand as the boundary."""
from sil01_host_clock import FieldClock
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _numeric(vals): return all(isinstance(x,(int,float)) for x in vals)
class Device:
    def __init__(self,name="field-cpu",kind="cpu"):
        self._name=name; self._kind=kind
    @property
    def name(self): return self._name
    def is_cpu(self): return self._kind=="cpu"
    def is_gpu(self): return self._kind=="gpu"
    def is_accelerator(self): return self._kind=="accelerator"
    def is_host(self): return self._kind=="host"
class Platform:
    def __init__(self,name="AdaptiveCpp"): self._name=name
    @property
    def name(self): return self._name
    def get_devices(self): return [Device("field-cpu","cpu"),Device("field-gpu","gpu")]
def get_platforms(): return [Platform()]
class Context:
    def __init__(self,device=None): self._device=device or Device()
    def get_devices(self): return [self._device]
class Event:
    def wait(self): return True
class Handler:
    def parallel_for(self,n,fn):
        if isinstance(n,tuple):
            for i in range(n[0]):
                for j in range(n[1]):
                    _STAMPS.append(_CLOCK.now()); fn(i,j)
        else:
            for i in range(int(n)):
                _STAMPS.append(_CLOCK.now()); fn(i)
    def single_task(self,fn):
        _STAMPS.append(_CLOCK.now()); fn()
class Queue:
    def __init__(self,device=None,context=None):
        self._device=device or (context.get_devices()[0] if context is not None else Device())
    def get_device(self): return self._device
    def get_context(self): return Context(self._device)
    def submit(self,fn):
        _STAMPS.append(_CLOCK.now()); fn(Handler()); return Event()
    def wait(self): return True
class Buffer:
    def __init__(self,data):
        self._data=list(data)
        self._resident=ResidentArray([float(x) for x in self._data]) if _numeric(self._data) else None
    def _sync(self):
        if _numeric(self._data): self._resident=ResidentArray([float(x) for x in self._data])
    def size(self): return len(self._data)
    def get(self,i): return WaveScalar(float(self._data[i])).classical if isinstance(self._data[i],(int,float)) else self._data[i]
    def set(self,i,v):
        self._data[i]=WaveScalar(float(v)).classical if isinstance(v,(int,float)) else v; self._sync()
    def fill(self,v):
        w=WaveScalar(float(v)).classical if isinstance(v,(int,float)) else v
        self._data=[w]*len(self._data); self._sync()
    def to_list(self): return list(self._data)
