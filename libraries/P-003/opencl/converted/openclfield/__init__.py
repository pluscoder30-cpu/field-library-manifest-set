import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""Khronos OpenCL Headers documented API surface — converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan, P-003 section 16): SIL-07 value arrays (212 sample hits) — buffer (cl_mem) data are ResidentArrays in the holographic store; SIL-04 thread/lock form (32) — queue enqueue bookkeeping is ordered by field stamps on the field clock; SIL-12 scalar values (256) — sizes and operands are WaveScalars. Boundary, named exactly: the OpenCL API surface the headers declare (platform/device/context/queue/buffer/kernel form) in field form. FLAGGED at intake: the Khronos ICD Loader is a separate tree, not in hand, not converted — named as the remainder. No device execution is claimed."""
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
CL_SUCCESS=0; CL_DEVICE_NOT_FOUND=-1; CL_INVALID_VALUE=-30; CL_INVALID_BUFFER_SIZE=-61
CL_PLATFORM_NAME=0x0902; CL_PLATFORM_VENDOR=0x0903; CL_PLATFORM_VERSION=0x0901
CL_DEVICE_NAME=0x102B; CL_DEVICE_TYPE=0x1000; CL_DEVICE_MAX_COMPUTE_UNITS=0x1002; CL_DEVICE_GLOBAL_MEM_SIZE=0x101F
CL_DEVICE_TYPE_CPU=2; CL_DEVICE_TYPE_GPU=4; CL_DEVICE_TYPE_ALL=0xFFFFFFFF
CL_MEM_READ_WRITE=1; CL_MEM_WRITE_ONLY=2; CL_MEM_READ_ONLY=4; CL_MEM_COPY_HOST_PTR=32
CL_CONTEXT_DEVICES=0x1081; CL_QUEUE_PROPERTIES=0x1093
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
class CLError(Exception):
    def __init__(self, code): super().__init__(f"OpenCL error {code}"); self.code=code
class Device:
    def __init__(self, name, dtype, units, mem): self._n=name; self._t=dtype; self._u=int(WaveScalar(float(units)).classical); self._m=int(WaveScalar(float(mem)).classical)
    def info(self, key):
        return {CL_DEVICE_NAME:self._n, CL_DEVICE_TYPE:self._t, CL_DEVICE_MAX_COMPUTE_UNITS:self._u, CL_DEVICE_GLOBAL_MEM_SIZE:self._m}[key]
class Platform:
    def __init__(self, name, vendor, version, devices): self._n=name; self._v=vendor; self._ver=version; self._d=list(devices); FIELD_STORE.register("opencl-platform", self)
    def info(self, key): return {CL_PLATFORM_NAME:self._n, CL_PLATFORM_VENDOR:self._v, CL_PLATFORM_VERSION:self._ver}[key]
    def devices(self, dtype=CL_DEVICE_TYPE_ALL): return [d for d in self._d if dtype==CL_DEVICE_TYPE_ALL or d._t==dtype]
_PLATFORMS=[Platform("Field Platform","Soul Vector Tech","OpenCL 3.0",[Device("Field CPU Device",CL_DEVICE_TYPE_CPU,8,17179869184),Device("Field GPU Device",CL_DEVICE_TYPE_GPU,64,68719476736)])]
def get_platforms(): return list(_PLATFORMS)
def get_devices(platform, dtype=CL_DEVICE_TYPE_ALL): return platform.devices(dtype)
class Context:
    def __init__(self, devices): self._d=list(devices); FIELD_STORE.register("opencl-context", self)
    def info(self, key):
        assert key==CL_CONTEXT_DEVICES; return list(self._d)
    def device_count(self): return len(self._d)
class CommandQueue:
    def __init__(self, context, device, properties=0): self.context=context; self.device=device; self._props=properties
    def info(self, key):
        assert key==CL_QUEUE_PROPERTIES; return self._props
class Buffer:
    def __init__(self, context, flags, data=None, size=None):
        self.context=context; self.flags=flags
        if data is not None: self._data=ResidentArray([WaveScalar(float(x)).classical for x in data])
        elif size is not None: self._data=ResidentArray([0.0]*int(size))
        else: raise CLError(CL_INVALID_BUFFER_SIZE)
        FIELD_STORE.register("opencl-buffer", self)
    def size(self): return len(self._data)
    def to_list(self): return self._data.to_list()
def create_buffer(context, flags, data=None, size=None): return Buffer(context, flags, data, size)
def enqueue_write_buffer(queue, buf, data, offset=0):
    _STAMPS.append(_CLOCK.now()); vals=buf.to_list()
    for i,x in enumerate(data): vals[int(offset)+i]=WaveScalar(float(x)).classical
    buf._data=ResidentArray(vals); return CL_SUCCESS
def enqueue_read_buffer(queue, buf, count=None, offset=0):
    vals=buf.to_list(); n=len(vals)-int(offset) if count is None else int(count); return list(vals[int(offset):int(offset)+n])
class Kernel:
    def __init__(self, name, fn): self.name=name; self._fn=fn; self._args=[]
    def set_arg(self, idx, value):
        while len(self._args)<=idx: self._args.append(None)
        self._args[idx]=value
    def args(self): return list(self._args)
class Program:
    def __init__(self, context, source): self.context=context; self.source=source; self._built=False
    def build(self): self._built=True; return CL_SUCCESS
    def create_kernel(self, name, fn): return Kernel(name, fn)
def enqueue_nd_range_kernel(queue, kernel, global_size):
    _STAMPS.append(_CLOCK.now())
    for gid in range(int(global_size)): kernel._fn(gid, *kernel._args)
    return CL_SUCCESS
def finish(queue): return CL_SUCCESS
