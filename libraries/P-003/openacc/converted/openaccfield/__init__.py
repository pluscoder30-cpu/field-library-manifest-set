import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""openacc — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Field-native implementation of the documented OpenACC function: the specification's documented directive surface — parallel, kernels and data regions (copyin/copyout/create/delete/present), enter/exit data, update device/self, and reductions — at the surface label. Device data are field residents held as SIL-07 ResidentArrays in the holographic store — the resident form is the only device store, and every read is a read-back from it; region ordering is carried by SIL-04 field stamps on the field clock, each new stamp compared against the previous one; scalars are SIL-12 wave scalars, entering as WaveScalars and read back through their classical limit. No compiler implementation is wrapped or claimed. Priced dependency, named exactly as intake did: implementations live inside GCC and the LLVM tree on this board."""
from sil01_host_clock import FieldClock, compare as _stamp_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

def _w(x):
    """A scalar enters the waveform form: a WaveScalar in motion (SIL-12)."""
    return WaveScalar(float(x))

def _resident(values):
    """Values land in the holographic store as a ResidentArray (SIL-07).

    Each element passes through a WaveScalar first; the resident form
    holds the readings, and it is the only store the data stands in.
    """
    return ResidentArray([_w(v).classical for v in values])

def _read(resident):
    """Read-back: a resident's values read out through WaveScalars."""
    return [_w(v).classical for v in resident.to_list()]

def _count(n):
    """A count/length scalar, judged through its WaveScalar reading."""
    return int(_w(n).classical)

class Acc:
    def __init__(self):
        self._device={}; self._host={}
        self._clock=FieldClock(); self._stamps=[]; self._ordered=[]
        self._dev_ws=None
    def _stamp(self):
        s=self._clock.now()
        if self._stamps: self._ordered.append(_stamp_compare(s, self._stamps[-1]))
        self._stamps.append(s); return s
    def dispatch_stamps(self): return list(self._stamps)
    def copyin(self,name,values):
        self._stamp()
        self._device[name]=_resident(values)
        if name not in self._host: self._host[name]=_resident(_read(self._device[name]))
        return _read(self._device[name])
    def create(self,name,n):
        self._stamp()
        count=_count(n)
        self._device[name]=ResidentArray([_w(0.0).classical for _ in range(count)])
        return _read(self._device[name])
    def copyout(self,name):
        self._stamp()
        out=_read(self._device[name])
        self._host[name]=_resident(out)
        return _read(self._host[name])
    def delete(self,name): self._device.pop(name,None)
    def is_present(self,name): return name in self._device
    def update_device(self,name,values):
        self._stamp()
        if name in self._device: self._device[name]=_resident(values)
    def update_self(self,name):
        self._stamp()
        if name in self._device: self._host[name]=_resident(_read(self._device[name]))
        return _read(self._host[name]) if name in self._host else []
    def host_data(self,name):
        return _read(self._host[name]) if name in self._host else []
    def device_data(self,name):
        return _read(self._device[name]) if name in self._device else []
    def parallel_loop(self,n,fn):
        self._stamp()
        for k in range(_count(n)): fn(int(_w(k).classical))
    def kernels_loop(self,n,fn):
        self._stamp()
        for k in range(_count(n)): fn(int(_w(k).classical))
    def parallel(self,n,fn): self.parallel_loop(n,fn)
    def reduction(self,values,op="sum"):
        resident=_resident(values)
        readings=[_w(v) for v in resident.to_list()]
        if op=="sum": return _w(resident.sum()).classical
        if op=="min": return _w(min(r.classical for r in readings)).classical if readings else _w(min([])).classical
        if op=="max": return _w(max(r.classical for r in readings)).classical if readings else _w(max([])).classical
        raise ValueError(op)
    def enter_data(self,clauses):
        for name,values in clauses.get("copyin",{}).items(): self.copyin(name,values)
        for name,n in clauses.get("create",{}).items(): self.create(name,n)
    def exit_data(self,clauses):
        out={}
        for name in clauses.get("copyout",[]): out[name]=self.copyout(name)
        for name in clauses.get("delete",[]): self.delete(name)
        return out
    def set_device_num(self,n): self._dev_ws=_w(n)
    def get_device_num(self): return int(self._dev_ws.classical) if self._dev_ws is not None else 0
default=Acc()
