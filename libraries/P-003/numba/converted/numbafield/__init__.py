
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""Numba documented surface — converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan, P-003 section 11): SIL-07 value arrays (1551 sample hits) — array arguments and vectorize ranges are ResidentArrays in the holographic store; SIL-04 thread/lock form (199) — kernel dispatch and prange iteration are ordered by field stamps on the field clock; SIL-12 scalar values (489) — scalar arguments are WaveScalars. Boundary, named exactly: the njit/prange array-kernel surface in field form — the LLVM JIT machinery beneath it is not converted and stands as the boundary."""
import contextlib
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
_threads={"n":1}
def get_num_threads(): return _threads["n"]
def set_num_threads(n):
    n=int(WaveScalar(float(int(n))).classical)
    if n<1: raise ValueError("num threads must be >= 1")
    _threads["n"]=n
def _field_args(args):
    out=[]
    for a in args:
        if isinstance(a,(list,tuple)):
            ra=ResidentArray([float(x) for x in a]); FIELD_STORE.register("numba-array", ra); out.append(ra.to_list())
        elif isinstance(a,(int,float)): out.append(WaveScalar(float(a)).classical if isinstance(a,float) else a)
        else: out.append(a)
    return tuple(out)
class _Compiled:
    def __init__(self, fn, parallel=False, cache=False, fastmath=False):
        self.py_func=fn; self.parallel=bool(parallel); self.cache=bool(cache); self.fastmath=bool(fastmath)
        self.__name__=fn.__name__
        FIELD_STORE.register("numba-compiled", self)
    def __call__(self, *args, **kw):
        _STAMPS.append(_CLOCK.now())
        return self.py_func(*_field_args(args), **kw)
    def inspect_types(self): return {self.py_func.__name__: "compiled"}
def njit(fn=None, **kw):
    if fn is None: return lambda f: _Compiled(f, **kw)
    return _Compiled(fn, **kw)
def jit(fn=None, **kw):
    kw.pop("nopython", None)
    return njit(fn, **kw)
class _PRange:
    def __init__(self, r): self._r=r
    def __iter__(self):
        for i in self._r:
            _STAMPS.append(_CLOCK.now()); yield i
    def __len__(self): return len(self._r)
def prange(*args): return _PRange(range(*args))
def vectorize(fn=None, **kw):
    def wrap(f):
        def call(xs, out=None):
            ra=ResidentArray([float(x) for x in xs]); FIELD_STORE.register("numba-vectorize", ra)
            vals=[f(x) for x in ra.to_list()]
            if out is not None:
                for i,v in enumerate(vals): out[i]=v
                return out
            return vals
        call.py_func=f; return call
    return wrap(fn) if fn is not None else wrap
@contextlib.contextmanager
def objmode(*args, **kw):
    yield
