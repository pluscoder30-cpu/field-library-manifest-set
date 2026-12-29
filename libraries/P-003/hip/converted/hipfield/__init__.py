import sys as _sys
from pathlib import Path as _Path
_ROADS=_Path(__file__).resolve().parents[5]/"board-000"/"roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0,str(_ROADS))
"""HIP runtime API documented surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase.
Roads: SIL-07 value arrays removed - device buffers are ResidentArrays in the holographic store; SIL-04 streams/locks carried by FieldLock field stamps; SIL-12 scalar sizes/codes are WaveScalars; SIL-01 event timing judged on the field clock.
Boundary, named exactly: the HIP runtime API surface in field form - no GPU execution is claimed; no ROCm driver, kernel launch or silicon GPU is converted or invoked. Device properties are the documented-surface values at this label.
"""
from sil07_value_arrays import ResidentArray
from sil04_thread_lock import FieldLock
from sil12_scalar_values import WaveScalar
from sil01_host_clock import FieldClock, PHI_INV2, elapsed as _clock_elapsed
SUCCESS=0; ERR_INVALID=1; ERR_NOMEM=2
_ERR={0:"hipSuccess",1:"hipErrorInvalidValue",2:"hipErrorOutOfMemory"}
_CLOCK=FieldClock(); _L=FieldLock(); _EVENT_STAMPS=[]
class DevBuf:
    def __init__(self,size): self._arr=ResidentArray([0.0]*size); self.size=size
    def __len__(self): return self.size
    def __getitem__(self,i): return int(self._arr.to_list()[i]) & 0xFF
    def __setitem__(self,i,v):
        vals=self._arr.to_list(); vals[i]=float(v); self._arr=ResidentArray(vals)
    def bytes(self): return bytes(int(v)&0xFF for v in self._arr.to_list())
def hipGetErrorString(code): return _ERR.get(int(WaveScalar(code).classical),"hipErrorUnknown")
def hipGetDeviceCount(): return int(WaveScalar(1).classical)
def hipGetDeviceProperties(dev=0): return {"name":"Field HIP Device (documented surface)","major":9,"minor":4,"totalGlobalMem":17179869184,"multiProcessorCount":104,"warpSize":64}
def hipMalloc(size):
    size=int(WaveScalar(size).classical)
    if size<=0: return (ERR_INVALID,None)
    return (SUCCESS,DevBuf(size))
def hipFree(buf): return SUCCESS
def _as_bytes(src): return src.bytes() if isinstance(src,DevBuf) else bytes(src)
def hipMemcpy(dst, src, kind="hipMemcpyHostToDevice"):
    data=_as_bytes(src)
    if isinstance(dst,DevBuf):
        vals=[float(b) for b in data[:len(dst)]]; old=dst._arr.to_list(); old[:len(vals)]=vals; dst._arr=ResidentArray(old); return SUCCESS
    n=min(len(dst),len(data)); dst[:n]=data[:n]; return SUCCESS
def hipMemset(buf, val, count):
    count=int(WaveScalar(count).classical)
    if isinstance(buf,DevBuf):
        vals=buf._arr.to_list()
        for i in range(min(count,len(vals))): vals[i]=float(val & 0xFF)
        buf._arr=ResidentArray(vals); return SUCCESS
    for i in range(min(count,len(buf))): buf[i]=val & 0xFF
    return SUCCESS
def hipStreamCreate(): 
    with _L: return {"destroyed":False,"stamp":_CLOCK.now()}
def hipStreamDestroy(s): s["destroyed"]=True; return SUCCESS
def hipDeviceSynchronize(): return SUCCESS
def _event_stamp(base,guest_ms): return base+float(WaveScalar(guest_ms).classical)*PHI_INV2
def event_stamps(): return list(_EVENT_STAMPS)
def hipEventElapsedMs(start,end):
    base=_CLOCK.stamp()
    start_stamp=_event_stamp(base,start); end_stamp=_event_stamp(base,end)
    _EVENT_STAMPS.append((start_stamp,end_stamp))
    judged=_clock_elapsed(start_stamp,end_stamp)/PHI_INV2
    return float(WaveScalar(round(judged,9)).classical)
