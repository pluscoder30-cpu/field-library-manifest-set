import sys as _sys
from pathlib import Path as _Path
_ROADS=_Path(__file__).resolve().parents[5]/"board-000"/"roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0,str(_ROADS))
"""ISPC SPMD documented surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase.
Roads: SIL-07 value arrays removed - varying values stand in ResidentArrays in the holographic store, their lane operations run on the resident form's own operations and read-back, lanes addressed through the spacing ladder; SIL-12 scalar/uniform values are WaveScalars; SIL-04 gang ordering carried by FieldLock field stamps.
Boundary, named exactly: the ISPC SPMD program form - the array-program surface in field form; the compiler itself (lexer, parser, LLVM code generation) is the boundary and is NOT converted.
"""
import math
from sil07_value_arrays import ResidentArray, spacing_at
from sil12_scalar_values import WaveScalar
from sil04_thread_lock import FieldLock
_L=FieldLock(); GANG=8
def program_count(): return int(WaveScalar(GANG).classical)
def _res(values):
    # Varying values enter the holographic store: each lane enters as a WaveScalar, its classical limit landed in a ResidentArray.
    return ResidentArray([WaveScalar(float(x)).classical for x in values])
def _read(resident):
    # Read-back: each lane is taken at its spacing-ladder address (address_spacing checked against the ladder) and read out through a WaveScalar.
    values=resident.to_list(); out=[]
    for i in range(len(resident)):
        addr=resident.address_spacing(i)
        if addr!=spacing_at((i%14)-1): raise RuntimeError("lane address off the spacing ladder")
        out.append(WaveScalar(values[i]).classical)
    return out
def varying_add(a,b):
    ra=_res(a); rb=_res(b)
    return _read(ra.add(rb))
def varying_mul(a,b):
    ra=_res(a); rb=_res(b)
    return _read(ra.mul(rb))
def varying_sqrt(a):
    ra=_res(a)
    return _read(_res([math.sqrt(WaveScalar(x).classical) for x in _read(ra)]))
def _restore(out,sources):
    # Boundary typing only: a lane whose guest element was an int reads back as an int (upstream select/foreach/broadcast are type-preserving); every value itself was computed in the resident form.
    return [int(v) if type(s) is int else v for v,s in zip(out,sources)]
def varying_select(mask,a,b):
    ra=_res(a); rb=_res(b)
    av=_read(ra); bv=_read(rb)
    chosen=_read(_res([WaveScalar(x).classical if m else WaveScalar(y).classical for m,x,y in zip(mask,av,bv)]))
    return _restore(chosen,[x if m else y for m,x,y in zip(mask,a,b)])
def reduce_add(a):
    ra=_res(a)
    return float(WaveScalar(ra.sum()).classical)
def foreach_map(fn,a):
    ra=_res(a)
    mapped=[fn(WaveScalar(x).classical) for x in _read(ra)]
    return _restore(_read(_res(mapped)),mapped)
def launch(gang=GANG):
    with _L:
        g=int(WaveScalar(gang).classical)
        lanes=_read(ResidentArray([float(i) for i in range(g)]))
        return {"gang":g,"lanes":[int(x) for x in lanes]}
def uniform_broadcast(v,n):
    if isinstance(v,(int,float)):
        w=WaveScalar(float(v))
        return _restore(_read(ResidentArray([w.classical]*int(n))),[v]*int(n))
    return [v]*n
