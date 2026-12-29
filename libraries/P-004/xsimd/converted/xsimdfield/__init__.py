import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""xsimd SIMD batch surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/xsimd): SIL-07 value arrays (175 sample hits) — the batch's lanes ARE a ResidentArray in the holographic store — the only lane store the batch holds, replaced whole by the result ResidentArray on every operation — and elementwise add/mul run on that ResidentArray's own operations; SIL-12 scalar values (3238) — lane elements and operands enter as WaveScalars, lane results and reductions are read back out through WaveScalars, and division/comparison are resolved by ratio/equality of WaveScalar readings; SIL-04 thread/lock form (2) — batch operation ordering is carried by field stamps on the FieldClock, each new stamp compared against the previous stamp. Boundary, named exactly: the SIMD batch/vector surface in field form; no claim that hardware SIMD instructions execute — the batch arithmetic surface is the label."""
import math
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _ORDERED=[]
def dispatch_stamps(): return list(_STAMPS)
def dispatch_ordered(): return list(_ORDERED)
def _stamp():
    s=_CLOCK.now()
    if _STAMPS: _ORDERED.append(_clock_compare(s,_STAMPS[-1])==1)
    _STAMPS.append(s)
    return s
def _resident_from(values):
    # Quantities enter the form as WaveScalars; their classical limits land in the resident store.
    return ResidentArray([WaveScalar(float(x)).classical for x in values])
def _read(resident):
    # Results are read back out of the resident form through WaveScalars.
    return [WaveScalar(x).classical for x in resident.to_list()]
class Batch:
    def __init__(self,values):
        _stamp()
        self._resident=_resident_from(values)
    @classmethod
    def _wrap(cls,resident):
        # A result ResidentArray becomes the new batch's lanes directly — no plain list in between.
        obj=cls.__new__(cls); _stamp(); obj._resident=resident; return obj
    @classmethod
    def load(cls,values): return cls(values)
    @classmethod
    def broadcast(cls,value,size):
        w=WaveScalar(float(value))
        return cls._wrap(ResidentArray([w.classical]*int(size)))
    def size(self): return len(self._resident)
    def to_list(self): return _read(self._resident)
    def store(self): return _read(self._resident)
    def _operand_resident(self,o):
        if isinstance(o,Batch): return o._resident
        w=WaveScalar(float(o))
        return ResidentArray([w.classical]*len(self._resident))
    def add(self,o):
        # ResidentArray's own add, on the resident forms themselves (waveform track checked in motion).
        track=self._resident.waveform_track()
        if len(track)!=len(self._resident): raise RuntimeError("waveform track out of step with resident lanes")
        return Batch._wrap(self._resident.add(self._operand_resident(o)))
    def mul(self,o):
        track=self._resident.waveform_track()
        if len(track)!=len(self._resident): raise RuntimeError("waveform track out of step with resident lanes")
        return Batch._wrap(self._resident.mul(self._operand_resident(o)))
    def sub(self,o):
        # Subtraction as addition of the negated operand resident, through ResidentArray.add.
        neg=_resident_from([-WaveScalar(y).classical for y in _read(self._operand_resident(o))])
        return Batch._wrap(self._resident.add(neg))
    def div(self,o):
        # Division resolved by ratio of WaveScalar readings from the two resident forms.
        a=_read(self._resident); b=_read(self._operand_resident(o))
        return Batch._wrap(_resident_from([WaveScalar(x).classical/WaveScalar(y).classical for x,y in zip(a,b)]))
    def neg(self): return Batch._wrap(_resident_from([-WaveScalar(x).classical for x in _read(self._resident)]))
    def abs(self): return Batch._wrap(_resident_from([abs(WaveScalar(x).classical) for x in _read(self._resident)]))
    def minimum(self,o):
        a=_read(self._resident); b=_read(self._operand_resident(o))
        return Batch._wrap(_resident_from([min(WaveScalar(x).classical,WaveScalar(y).classical) for x,y in zip(a,b)]))
    def maximum(self,o):
        a=_read(self._resident); b=_read(self._operand_resident(o))
        return Batch._wrap(_resident_from([max(WaveScalar(x).classical,WaveScalar(y).classical) for x,y in zip(a,b)]))
    def sqrt(self): return Batch._wrap(_resident_from([math.sqrt(WaveScalar(x).classical) for x in _read(self._resident)]))
    def hadd(self): return WaveScalar(self._resident.sum()).classical
    def hmin(self): return WaveScalar(min(_read(self._resident))).classical
    def hmax(self): return WaveScalar(max(_read(self._resident))).classical
    def select(self,mask,other):
        a=_read(self._resident); b=_read(other._resident)
        return Batch._wrap(_resident_from([WaveScalar(x).classical if m else WaveScalar(y).classical for x,m,y in zip(a,mask,b)]))
    def eq_mask(self,o):
        a=_read(self._resident); b=_read(o._resident)
        return [WaveScalar(x)==WaveScalar(y) for x,y in zip(a,b)]
def batch(values): return Batch(values)
def batch_bool(mask): return [bool(m) for m in mask]
