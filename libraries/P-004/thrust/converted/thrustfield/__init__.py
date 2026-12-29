import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""thrust surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/thrust): SIL-07 value arrays (53 sample hits) — sequence data held as ResidentArrays in the holographic store, and the operations below run on the resident form (its iteration, mul/sum and re-synced output arrays); SIL-04 thread/lock form (20) — algorithm dispatch ordering is carried by field stamps on the field clock, and each new stamp is compared against the previous one on that clock; SIL-12 scalar values (288) — elements, inits and results are WaveScalars, constructed from the input, advanced in motion as an algorithm steps, and read back via .classical. NO CUDA/device execution is claimed for the field form. Boundary, named exactly: the Thrust parallel-algorithms surface from the CCCL tree in field form — CUDA/device execution is not converted and stands as the boundary. Non-numeric guest payloads (e.g. the values in sort_by_key) cannot land in the numeric resident/wave forms; they are carried by the index the form computation produces and are read at that boundary, as the record states."""
from sil01_host_clock import FieldClock, compare as _clock_compare, elapsed as _clock_elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _ORDER=[]
def dispatch_stamps(): return list(_STAMPS)
def dispatch_order(): return list(_ORDER)
def _stamp():
    s=_CLOCK.now()
    if _STAMPS:
        # Judgement side of the clock: the new stamp is compared against
        # the previous dispatch stamp on the field clock itself.
        _ORDER.append((_clock_compare(s,_STAMPS[-1]), _clock_elapsed(_STAMPS[-1],s)))
    _STAMPS.append(s); return s
def _is_num(x): return isinstance(x,(int,float)) and not isinstance(x,bool)
def _resident(vals):
    """Land a sequence in the holographic store as a ResidentArray.

    Returns None only for non-numeric guest payloads, which the numeric
    resident form cannot hold; callers then carry those values by index.
    """
    return ResidentArray([float(x) for x in vals]) if all(_is_num(x) for x in vals) else None
def _pairs(res, vals):
    """One (WaveScalar, guest-is-int) pair per resident element.

    The wave carries the quantity, advanced in motion; the flag carries
    only the guest type, so the read-back restores each element in its
    own type (int stays int — the reduce capture fault in the record).
    """
    return [(WaveScalar(v, step=i+1).advance(), type(vals[i]) is int) for i,v in enumerate(res)]
def _read(w, is_int): return int(w.classical) if is_int else float(w.classical)
def _read_pairs(pairs):
    """Read a result sequence out of a re-synced output ResidentArray."""
    res=ResidentArray([w.classical for w,_ in pairs])
    return [int(v) if k else float(v) for v,(_,k) in zip(res.to_list(), pairs)]
def _through(value, step=1):
    """Pass one scalar quantity through WaveScalar and read it back.

    Numeric values are constructed as a WaveScalar, advanced in motion,
    and read via .classical, restored to the value's own guest type.
    Non-numeric guest values pass at the boundary unchanged, as the
    record states.
    """
    if _is_num(value):
        w=WaveScalar(float(value), step=step).advance()
        return int(w.classical) if type(value) is int else float(w.classical)
    return value
def _all_int(vals): return all(type(x) is int for x in vals)
import math
def sort(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return sorted(vals)
    pairs=sorted(_pairs(res,vals), key=lambda p: p[0].classical)
    return _read_pairs(pairs)
def stable_sort(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return sorted(vals)
    pairs=sorted(_pairs(res,vals), key=lambda p: p[0].classical)
    return _read_pairs(pairs)
def sort_by_key(keys,values):
    _stamp(); kvals=list(keys); vvals=list(values); res=_resident(kvals)
    if res is None:
        pairs=sorted(zip(kvals,vvals), key=lambda p: p[0]); return ([p[0] for p in pairs],[p[1] for p in pairs])
    kpairs=_pairs(res,kvals)
    order=sorted(range(len(kpairs)), key=lambda i: kpairs[i][0].classical)
    return (_read_pairs([kpairs[i] for i in order]), [vvals[i] for i in order])
def copy(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return [_through(x) for x in vals]
    return _read_pairs(_pairs(res,vals))
def fill(seq,value):
    _stamp(); vals=list(seq)
    if not _is_num(value): return [value]*len(vals)
    w=WaveScalar(float(value)).advance()
    res=ResidentArray([w.classical]*len(vals))
    return [int(v) if type(value) is int else float(v) for v in res.to_list()]
def generate(n,fn):
    _stamp(); count=_through(int(n)); pairs=[]
    for i in range(count):
        r=fn(_through(i, step=i+1))
        if _is_num(r): pairs.append((WaveScalar(float(r), step=i+1).advance(), type(r) is int))
        else: pairs.append((r, None))
    if all(k is not None for _,k in pairs): return _read_pairs(pairs)
    return [w if k is None else _read(w,k) for w,k in pairs]
def transform(seq,fn):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return [fn(x) for x in vals]
    pairs=[]
    for i,(w,k) in enumerate(_pairs(res,vals)):
        r=fn(_read(w,k))
        if _is_num(r): pairs.append((WaveScalar(float(r), step=i+1).advance(), type(r) is int))
        else: pairs.append((r, None))
    if all(k is not None for _,k in pairs): return _read_pairs(pairs)
    return [w if k is None else _read(w,k) for w,k in pairs]
def transform2(a,b,fn):
    _stamp(); av=list(a); bv=list(b); ra=_resident(av); rb=_resident(bv)
    if ra is None or rb is None: return [fn(x,y) for x,y in zip(av,bv)]
    pairs=[]
    for i,((wa,ka),(wb,kb)) in enumerate(zip(_pairs(ra,av),_pairs(rb,bv))):
        r=fn(_read(wa,ka), _read(wb,kb))
        if _is_num(r): pairs.append((WaveScalar(float(r), step=i+1).advance(), type(r) is int))
        else: pairs.append((r, None))
    if all(k is not None for _,k in pairs): return _read_pairs(pairs)
    return [w if k is None else _read(w,k) for w,k in pairs]
def reduce(seq,init=0):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None:
        r=init
        for x in vals: r=r+x
        return r
    # The reduction runs on the resident form: its sum, met by the init
    # carried as a WaveScalar; the total is read back from a WaveScalar.
    total=WaveScalar(res.sum(), step=len(vals)+1).advance()
    acc=WaveScalar(total.classical + WaveScalar(float(init), step=1).classical, step=len(vals)+2).advance()
    return int(acc.classical) if _all_int(vals) and type(init) is int else float(acc.classical)
def inner_product(a,b,init=0):
    _stamp(); av=list(a); bv=list(b); ra=_resident(av); rb=_resident(bv)
    if ra is None or rb is None:
        r=init
        for x,y in zip(av,bv): r=r+x*y
        return r
    # Products run on the resident forms (ResidentArray.mul), the sum on
    # the product array, the init meets it as a WaveScalar.
    prod=ra.mul(rb)
    total=WaveScalar(prod.sum() + WaveScalar(float(init), step=1).classical, step=len(av)+1).advance()
    return int(total.classical) if _all_int(av) and _all_int(bv) and type(init) is int else float(total.classical)
def count(seq,value):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None or not _is_num(value): return sum(1 for x in vals if x==value)
    target=WaveScalar(float(value)).advance()
    return _through(sum(1 for w,_ in _pairs(res,vals) if w.classical==target.classical))
def count_if(seq,pred):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return _through(sum(1 for x in vals if pred(x)))
    return _through(sum(1 for w,k in _pairs(res,vals) if pred(_read(w,k))))
def find(seq,value):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None or not _is_num(value):
        for i,x in enumerate(vals):
            if x==value: return i
        return None
    target=WaveScalar(float(value)).advance()
    for i,(w,_) in enumerate(_pairs(res,vals)):
        if w.classical==target.classical: return _through(i, step=i+1)
    return None
def find_if(seq,pred):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None:
        for i,x in enumerate(vals):
            if pred(x): return i
        return None
    for i,(w,k) in enumerate(_pairs(res,vals)):
        if pred(_read(w,k)): return _through(i, step=i+1)
    return None
def equal(a,b):
    _stamp(); av=list(a); bv=list(b); ra=_resident(av); rb=_resident(bv)
    if ra is None or rb is None: return av==bv
    if len(ra)!=len(rb): return False
    return all(wa.classical==wb.classical for (wa,_),(wb,_) in zip(_pairs(ra,av),_pairs(rb,bv)))
def mismatch(a,b):
    _stamp(); av=list(a); bv=list(b); ra=_resident(av); rb=_resident(bv)
    if ra is None or rb is None:
        for i,(x,y) in enumerate(zip(av,bv)):
            if x!=y: return i
        if len(av)!=len(bv): return min(len(av),len(bv))
        return None
    for i,((wa,_),(wb,_)) in enumerate(zip(_pairs(ra,av),_pairs(rb,bv))):
        if wa.classical!=wb.classical: return _through(i, step=i+1)
    if len(ra)!=len(rb): return _through(min(len(ra),len(rb)))
    return None
def adjacent_difference(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None:
        if not vals: return []
        return [vals[0]]+[vals[i]-vals[i-1] for i in range(1,len(vals))]
    pairs=_pairs(res,vals)
    if not pairs: return []
    out=[pairs[0]]
    for i in range(1,len(pairs)):
        d=WaveScalar(pairs[i][0].classical-pairs[i-1][0].classical, step=i+1).advance()
        out.append((d, pairs[i][1] and pairs[i-1][1]))
    return _read_pairs(out)
def inclusive_scan(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None:
        out=[]; r=0
        for x in vals: r=r+x; out.append(r)
        return out
    out=[]; acc=None; acc_int=True
    for i,(w,k) in enumerate(_pairs(res,vals)):
        if acc is None: acc=w; acc_int=k
        else:
            acc=WaveScalar(acc.classical+w.classical, step=i+1).advance(); acc_int=acc_int and k
        out.append((acc, acc_int))
    return _read_pairs(out)
def exclusive_scan(seq,init=0):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None:
        out=[]; r=init
        for x in vals: out.append(r); r=r+x
        return out
    out=[]; acc=WaveScalar(float(init), step=1).advance(); acc_int=type(init) is int
    for i,(w,k) in enumerate(_pairs(res,vals)):
        out.append((acc, acc_int))
        acc=WaveScalar(acc.classical+w.classical, step=i+2).advance(); acc_int=acc_int and k
    return _read_pairs(out)
def unique(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None:
        out=[]
        for x in vals:
            if not out or out[-1]!=x: out.append(x)
        return out
    out=[]
    for p in _pairs(res,vals):
        if not out or out[-1][0].classical!=p[0].classical: out.append(p)
    return _read_pairs(out)
def reverse(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return list(reversed(vals))
    return _read_pairs(list(reversed(_pairs(res,vals))))
def min_element(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return min(vals)
    w,k=min(_pairs(res,vals), key=lambda p: p[0].classical)
    return _read(w,k)
def max_element(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return max(vals)
    w,k=max(_pairs(res,vals), key=lambda p: p[0].classical)
    return _read(w,k)
def is_sorted(seq):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return all(vals[i]<=vals[i+1] for i in range(len(vals)-1))
    pairs=_pairs(res,vals)
    return all(pairs[i][0].classical<=pairs[i+1][0].classical for i in range(len(pairs)-1))
def partition(seq,pred):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return ([x for x in vals if pred(x)],[x for x in vals if not pred(x)])
    tpairs=[]; fpairs=[]
    for w,k in _pairs(res,vals):
        (tpairs if pred(_read(w,k)) else fpairs).append((w,k))
    return (_read_pairs(tpairs), _read_pairs(fpairs))
def remove_if(seq,pred):
    _stamp(); vals=list(seq); res=_resident(vals)
    if res is None: return [x for x in vals if not pred(x)]
    kept=[(w,k) for w,k in _pairs(res,vals) if not pred(_read(w,k))]
    return _read_pairs(kept)
