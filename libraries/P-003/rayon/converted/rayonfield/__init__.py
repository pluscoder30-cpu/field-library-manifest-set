import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""rayon parallel-iterator surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-003/rayon): SIL-07 value arrays (11 sample hits) — iterator data stands only as ResidentArrays in the holographic store: the values ResidentArray and the kind ResidentArray are the only element stores ParIter holds, and every operation runs on their read-back; SIL-04 thread/lock form (65) — parallel-iterator, join and scope ordering is carried by field stamps on the FieldClock, each new stamp compared against the previous stamp, not by work-stealing; SIL-12 scalar values (106) — elements and operands enter as WaveScalars, are advanced in motion, and results are read back through WaveScalars. No lock-free or work-stealing claim is made for the field form — where it orders, it orders by field stamps. Boundary, named exactly: the rayon parallel-iterator surface (par_iter, join, scope) in field form — the Rust work-stealing runtime beneath it is not converted and stands as the boundary."""
import math
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _ORDERED=[]
def dispatch_stamps(): return list(_STAMPS)
def dispatch_ordered(): return list(_ORDERED)
def _stamp():
    s=_CLOCK.stamp()
    if _STAMPS: _ORDERED.append(_clock_compare(s,_STAMPS[-1])==1)
    _STAMPS.append(s)
    return s
def _wave(x,step=1):
    # A quantity enters the waveform form and is advanced in motion before its reading is taken.
    return WaveScalar(float(x),step).advance()
def _kind_of(x):
    if isinstance(x,bool): return 4
    if isinstance(x,int): return 1
    if isinstance(x,float): return 2
    return 3
def _decode(value,kind,payloads):
    k=int(_wave(kind).classical)
    if k==1: return int(_wave(value).classical)
    if k==2: return float(_wave(value).classical)
    if k==4: return bool(int(_wave(value).classical))
    return payloads[int(_wave(value).classical)]
class ParIter:
    def __init__(self,items):
        _stamp()
        values=[]; kinds=[]; payloads=[]
        for x in list(items):
            k=_kind_of(x)
            kinds.append(_wave(k).classical)
            if k==3:
                values.append(_wave(len(payloads)).classical); payloads.append(x)
            else:
                values.append(_wave(x).classical)
        self._resident=ResidentArray(values)
        self._kinds=ResidentArray(kinds)
        self._payloads=payloads if payloads else None
    def _read(self):
        # Every operation starts here: elements read back out of the two ResidentArrays through WaveScalars.
        values=[_wave(v).classical for v in self._resident.to_list()]
        kinds=[_wave(k).classical for k in self._kinds.to_list()]
        return [_decode(v,k,self._payloads) for v,k in zip(values,kinds)]
    def _kinds_read(self):
        return [int(_wave(k).classical) for k in self._kinds.to_list()]
    def _all_numeric(self):
        return all(k!=3 for k in self._kinds_read())
    def map(self,fn):
        _stamp()
        return ParIter([fn(x) for x in self._read()])
    def filter(self,pred):
        _stamp()
        return ParIter([x for x in self._read() if pred(x)])
    def collect(self):
        _stamp()
        return self._read()
    def sum(self):
        _stamp()
        if self._all_numeric():
            # The resident form's own sum, read back through a WaveScalar.
            return _wave(self._resident.sum()).classical
        return math.fsum(float(_wave(float(x)).classical) for x in self._read())
    def count(self):
        _stamp()
        return int(_wave(len(self._resident)).classical)
    def min(self):
        _stamp()
        items=self._read()
        if self._all_numeric():
            pairs=list(zip(items,self._kinds_read()))
            v,k=min(pairs,key=lambda p: _wave(float(p[0])).classical)
            return _decode(float(v),k,self._payloads)
        return min(items)
    def max(self):
        _stamp()
        items=self._read()
        if self._all_numeric():
            pairs=list(zip(items,self._kinds_read()))
            v,k=max(pairs,key=lambda p: _wave(float(p[0])).classical)
            return _decode(float(v),k,self._payloads)
        return max(items)
    def for_each(self,fn):
        _stamp()
        for x in self._read(): fn(x)
    def find_any(self,pred):
        _stamp()
        for x in self._read():
            if pred(x): return x
        return None
    def reduce(self,identity,op):
        _stamp()
        if isinstance(identity,(int,float)) and not isinstance(identity,bool):
            r=_decode(float(_wave(identity).classical),_kind_of(identity),self._payloads)
        else:
            r=identity
        for x in self._read():
            r=op(r,x)
            if isinstance(r,(int,float)) and not isinstance(r,bool):
                r=_decode(float(_wave(r).classical),_kind_of(r),self._payloads)
        return r
    def sort(self):
        _stamp()
        items=self._read()
        if self._all_numeric():
            # Ordering judged from WaveScalar readings taken in motion.
            ordered=sorted(items,key=lambda x: _wave(float(x)).classical)
        else:
            ordered=sorted(items)
        return ParIter(ordered)
def par_iter(items):
    _stamp()
    return ParIter(items)
def par_sort(items):
    _stamp()
    return ParIter(items).sort().collect()
def join(a,b):
    _stamp()
    ra=a(); _stamp(); rb=b(); _stamp()
    return (ra,rb)
def scope(fn):
    _stamp()
    result=fn(Scope()); _stamp()
    return result
class Scope:
    def spawn(self,fn):
        _stamp(); fn(); _stamp()
def par_chunks(items,n):
    _stamp()
    data=ParIter(items)._read()
    size=int(_wave(int(n)).classical)
    return [data[i:i+size] for i in range(0,len(data),size)]
def par_windows(items,n):
    _stamp()
    data=ParIter(items)._read()
    size=int(_wave(int(n)).classical)
    return [data[i:i+size] for i in range(0,len(data)-size+1)] if len(data)>=size else []
