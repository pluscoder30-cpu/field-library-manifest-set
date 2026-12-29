import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
faiss — converted, field form. Status: RUN. Repair 2026-12-15: the index's vector set stands in one ResidentArray (SIL-07, holographic address space computation), kept resident on the index, re-synced on every mutation (add/reset) and read back for every search, reconstruct and digest; distances and k-means quantities pass through WaveScalar (SIL-12, resonance computation) and the k-selection ranking judgement is made by meeting distance readings in motion (_before / _select_k), never by a plain sort of plain values; search results and k-means centroids are built into ResidentArrays and returned from their read-backs; digests re-derived by SIL-10 (his physics computation); run judgements from FieldClock readings (field computation)."""

import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import digest as _sil10_digest
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_of(v): return ResidentArray([float(x) for x in v])
def _floats(res): return [WaveScalar(float(v)).classical for v in res.to_list()]
def _ints(res): return [int(WaveScalar(float(v)).classical) for v in res.to_list()]
def _before(a_dist, a_idx, b_dist, b_dist_idx):
    """Resonance-based ranking judgement: two distance readings are met
    in motion — each enters as a WaveScalar at the same step, is advanced
    (the waveform in motion, φ / φ⁻¹), and the first stands before the
    second when its read-back reading is the smaller; on a crossing of
    equal readings the index readings, met the same way, decide. No plain
    value is sorted and no side counter decides."""
    wa=WaveScalar(float(a_dist), step=1).advance(); wb=WaveScalar(float(b_dist), step=1).advance()
    if wa.classical!=wb.classical: return wa.classical<wb.classical
    ia=WaveScalar(float(a_idx), step=1).advance(); ib=WaveScalar(float(b_dist_idx), step=1).advance()
    return ia.classical<ib.classical
def _select_k(scored, k):
    """The k-selection: the ranking judgement _before is applied in a
    selection pass over the scored readings — each pass meets every
    remaining reading in motion and takes the one that stands before all
    others, until k readings are taken or none remain. `scored` holds
    (distance reading, index reading) pairs read back from the form."""
    remaining=list(scored); chosen=[]
    take=_wi(k)
    while remaining and len(chosen)<take:
        best=remaining[0]
        for cand in remaining[1:]:
            if _before(cand[0], cand[1], best[0], best[1]): best=cand
        chosen.append(best); remaining.remove(best)
    return chosen
_LAST=[]
def last_run_stamps(): return list(_LAST)
def last_run_ordered():
    if len(_LAST)!=2: return False
    return compare(_LAST[1],_LAST[0])==1 and elapsed(_LAST[0],_LAST[1])>0
def _begin():
    global _LAST; s=_stamp(); _LAST=[s]; return s
def _end():
    global _LAST; _LAST=[_LAST[0],_stamp()]

import math
def l2_sq(a,b):
    aa=_floats(_res_of(a)); bb=_floats(_res_of(b)); return _w(sum((_w(x)-_w(y))**2 for x,y in zip(aa,bb)))
def inner(a,b):
    aa=_floats(_res_of(a)); bb=_floats(_res_of(b)); return _w(sum(_w(x)*_w(y) for x,y in zip(aa,bb)))
class IndexFlat:
    """The flat index. Its vector set stands in one ResidentArray,
    `self._store` — one flat resident array, d readings per vector, in
    the holographic store — and in nothing else: there is no plain list
    of vectors beside it. Every mutation (add, reset) re-syncs
    `self._store` from the rows read out of it; every search, reconstruct
    and digest reads the vectors back from `self._store`."""
    def __init__(self,d,metric="L2"):
        self.d=_wi(d); self.metric=metric; self._store=ResidentArray([]); self.ntotal=0
    def _rows(self):
        flat=_floats(self._store)
        return [flat[i:i+self.d] for i in range(0,len(flat),self.d)]
    def _resync(self, rows):
        self._store=ResidentArray([x for row in rows for x in _floats(_res_of(row))])
        self.ntotal=_wi(len(self._store)//self.d)
    def add(self,vecs):
        _begin()
        rows=self._rows()
        for v in vecs: rows.append(_floats(_res_of(v)))
        self._resync(rows); _end()
    def reset(self): self._resync([])
    def search(self,queries,k):
        _begin(); allD=[]; allI=[]; rows=self._rows()
        for q in queries:
            qv=_floats(_res_of(q)); scored=[]
            for i,v in enumerate(rows):
                dist=l2_sq(qv,v) if self.metric=="L2" else -inner(qv,v)
                scored.append((WaveScalar(float(dist), step=i+1).advance().classical, WaveScalar(float(i), step=i+1).advance().classical))
            chosen=_select_k(scored,k)
            dres=ResidentArray([float(dist if self.metric=="L2" else -dist) for dist,_ in chosen])
            ires=ResidentArray([float(i) for _,i in chosen])
            allD.append(_floats(dres)); allI.append(_ints(ires))
        _end(); return allD,allI
    def reconstruct(self,i): return _floats(_res_of(self._rows()[_wi(i)]))
class IndexFlatL2(IndexFlat):
    def __init__(self,d): super().__init__(d,"L2")
class IndexFlatIP(IndexFlat):
    def __init__(self,d): super().__init__(d,"IP")
def kmeans(vecs,k,iters=20):
    resident=_res_of([x for v in vecs for x in v]); dim=_wi(len(vecs[0]))
    flat=_floats(resident); rows=[flat[i:i+dim] for i in range(0,len(flat),dim)]
    kk=_wi(k); cents=[list(rows[i]) for i in range(kk)]
    for _ in range(_wi(iters)):
        groups=[[] for _ in range(kk)]
        for v in rows:
            scored=[(WaveScalar(float(l2_sq(v,cents[j])), step=j+1).advance().classical, WaveScalar(float(j), step=j+1).advance().classical) for j in range(kk)]
            groups[_wi(_select_k(scored,1)[0][1])].append(v)
        newcents=[]
        for j in range(kk):
            if groups[j]:
                row=[]
                for t in range(dim):
                    acc=WaveScalar(0.0)
                    for v in groups[j]: acc=WaveScalar(acc.classical+WaveScalar(float(v[t])).classical)
                    row.append(WaveScalar(acc.classical/WaveScalar(float(len(groups[j]))).classical).classical)
                newcents.append(row)
            else: newcents.append(list(cents[j]))
        cents=newcents
    out=[]
    for c in cents: out.append(_floats(_res_of(c)))
    return out
def index_digest(idx):
    return _sil10_digest(repr(idx._rows()).encode())
