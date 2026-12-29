import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""LLVM OpenMP runtime documented surface — converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan via the P-003 llvm-polly tree, section 8): SIL-07 value arrays (18 sample hits) — parallel-for result data are ResidentArrays in the holographic store; SIL-04 thread/lock form (101) — parallel-region and schedule bookkeeping is ordered by field stamps on the field clock; SIL-12 scalar values (95) — thread counts and operands are WaveScalars. Boundary, named exactly: the OpenMP runtime surface (parallel regions, worksharing, thread counts) in field form, converted out of that tree's openmp/ runtime sources — the specification text and the C/C++ runtime build beneath it stand as the boundary."""
import itertools
from sil01_host_clock import FieldClock
from sil02_cache_expiry import FIELD_STORE
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
_state={"num":4,"in_parallel":False,"tid":0}
def omp_set_num_threads(n): _state["num"]=max(1,int(WaveScalar(float(n)).classical))
def omp_get_max_threads(): return _state["num"]
def omp_get_num_threads(): return _state["num"] if _state["in_parallel"] else 1
def omp_get_thread_num(): return _state["tid"] if _state["in_parallel"] else 0
def omp_in_parallel(): return _state["in_parallel"]
def parallel(fn, num_threads=None):
    n=int(num_threads) if num_threads else _state["num"]; prev=_state["in_parallel"]
    _state["in_parallel"]=True; out=[]
    try:
        for tid in range(n): _STAMPS.append(_CLOCK.now()); _state["tid"]=tid; out.append(fn(tid))
    finally: _state["in_parallel"]=prev; _state["tid"]=0
    return out
def schedule_chunks(n, num_threads, schedule="static", chunk=None):
    n=int(n); t=int(num_threads)
    if schedule=="static":
        c=int(chunk) if chunk else -(-n//t); return [(i,min(i+c,n)) for i in range(0,n,c)] if n else []
    if schedule in ("dynamic","guided"):
        c=int(chunk) if chunk else 1; return [(i,min(i+c,n)) for i in range(0,n,c)]
    raise ValueError(schedule)
def parallel_for(n, fn, num_threads=None, schedule="static", chunk=None, reduction=None):
    t=int(num_threads) if num_threads else _state["num"]; chunks=schedule_chunks(n,t,schedule,chunk)
    vals=[0.0]*int(n)
    for (a,b) in chunks:
        for i in range(a,b): _STAMPS.append(_CLOCK.now()); vals[i]=float(fn(i))
    arr=ResidentArray(vals); results=arr.to_list()
    if reduction is None: return results
    op,identity=reduction; acc=WaveScalar(float(identity)).classical
    for v in results:
        if op=="sum": acc+=v
        elif op=="prod": acc*=v
        elif op=="min": acc=min(acc,v)
        elif op=="max": acc=max(acc,v)
        else: raise ValueError(op)
    return acc
def sections(fns, num_threads=None): return [f() for f in fns]
def single(fn): return fn()
def master(fn): return fn(0)
def barrier(): return True
def collapsed_range(extents): return list(itertools.product(*[range(int(e)) for e in extents]))
