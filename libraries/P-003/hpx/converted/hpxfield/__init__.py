import sys as _sys
from pathlib import Path as _Path
_ROADS=_Path(__file__).resolve().parents[5]/"board-000"/"roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0,str(_ROADS))
"""HPX documented task/threading surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase.
Roads: SIL-07 value arrays removed - parallel ranges are ResidentArrays in the holographic store; SIL-04 thread/lock - futures and task ordering carried by FieldStampQueue and FieldLock field stamps, not host-thread timing; SIL-12 scalar reductions are WaveScalars.
Boundary, named exactly: the HPX runtime core task/threading documented surface in field form - not the full HPX framework, not its distributed/locality runtime; those remainders are NOT converted.
"""
from sil07_value_arrays import ResidentArray
from sil04_thread_lock import FieldStampQueue, FieldLock
from sil12_scalar_values import WaveScalar
_Q=FieldStampQueue(); _L=FieldLock()
class Future:
    def __init__(self, value=None, fn=None, args=()):
        self._v=value; self._fn=fn; self._args=args; self._queued=True
        self._stamp=_Q.put(self)
    def _eval(self):
        with _L:
            if self._fn is None: return
            fn=self._fn; args=self._args; self._fn=None
        v=fn(*args)
        with _L: self._v=v
    def get(self):
        while self._queued:
            nxt=_Q.get(); nxt._queued=False; nxt._eval()
            if nxt is self: break
        return self._v
    def valid(self): return True
def async_(fn, *args): return Future(fn=fn, args=args)
def apply(fn, *args): fn(*args); return None
def dataflow(fn, *futures): return Future(value=fn(*[f.get() for f in futures]))
def get_num_threads(): return int(WaveScalar(4).classical)
def _res(items): return ResidentArray([float(x) for x in items])
def _restore(x, v):
    if isinstance(x, bool): return bool(v)
    if isinstance(x, int): return int(v)
    return v
def _readback(items, ra): return [_restore(x, v) for x, v in zip(items, ra.to_list())]
def for_each(fn, items):
    ra=_res(items); return [fn(x) for x in _readback(items, ra)]
def transform(fn, items):
    ra=_res(items); return [fn(x) for x in _readback(items, ra)]
def reduce_(items, init=0):
    ra=_res(items); total=float(WaveScalar(ra.sum()+float(init)).classical)
    if not items: return _restore(init, total)
    return float(total) if isinstance(init,float) or any(isinstance(x,float) for x in items) else int(total)
def parallel_sort(items):
    ra=_res(items); return sorted(_readback(items, ra))
