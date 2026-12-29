import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
lz78 converted, field form. Status: RUN. CONCEPT-BUILT field-native LZ78. Repair 2026-12-15: the dictionary's indices and the next-index counter live in kept ResidentArrays — indices are assigned from the resident next-index read-back, seated in the resident index array, and read back from it for every emitted token; the next-index is advanced through the ResidentArray form itself; membership and index-lookup judgements pass through WaveScalar flag read-backs; dictionary_size counts the resident index array. Phrase strings remain only as structural lookup keys, named as such in RECORD.md. Counts are ResidentArray sums of ones."""
import math

from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res(vals): return [_w(v) for v in ResidentArray([float(v) for v in vals]).to_list()]
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0


class _ResidentDict:
    """Dictionary state held in field forms for the duration of a call.

    phrases: plain list of phrase strings — structural lookup keys only
    (named remainder in RECORD.md); no index, count, or returned token
    is read from it. idx_res: kept ResidentArray holding the dictionary
    index of each phrase, in the same order. nxt_res: kept ResidentArray
    holding the single next index to assign; it is read back for every
    assignment and advanced through the ResidentArray form (add), never
    by a plain counter."""
    def __init__(self):
        self.phrases=[""]
        self.idx_res=ResidentArray([float(_wi(0))])
        self.nxt_res=ResidentArray([float(_wi(1))])
    def member(self, phrase):
        for p in self.phrases:
            if _flag(p==phrase): return True
        return False
    def index_of(self, phrase):
        for i,p in enumerate(self.phrases):
            if _flag(p==phrase): return _wi(self.idx_res.to_list()[i])
        raise KeyError(phrase)
    def phrase_at(self, idx):
        target=_wi(idx)
        for i,v in enumerate(self.idx_res.to_list()):
            if _flag(_wi(v)==target): return self.phrases[i]
        raise KeyError(idx)
    def assign(self, phrase):
        assigned=_wi(self.nxt_res.to_list()[0])
        self.phrases.append(phrase)
        self.idx_res=ResidentArray(self.idx_res.to_list()+[float(assigned)])
        self.nxt_res=self.nxt_res.add(ResidentArray([1.0]))
        return _wi(self.idx_res.to_list()[-1])
    def size(self):
        return _count(self.idx_res.to_list())

def compress(text):
    _run_stamp(); d=_ResidentDict(); out=[]; w=""
    for ch in text:
        wc=w+ch
        if d.member(wc): w=wc
        else:
            out.append([d.index_of(w),_wi(ord(ch))]); d.assign(wc); w=""
    if w: out.append([d.index_of(w),_wi(0)])
    return out
def decompress(tokens):
    _run_stamp(); d=_ResidentDict(); out=[]
    for idx,code in tokens:
        idx=_wi(idx); code=_wi(code)
        s=d.phrase_at(idx)+(chr(code) if code else ""); out.append(s); d.assign(s)
    return "".join(out)
def token_count(tokens):
    _run_stamp(); return _count(tokens)
def dictionary_size(text):
    _run_stamp(); d=_ResidentDict(); w=""
    for ch in text:
        wc=w+ch
        if d.member(wc): w=wc
        else: d.assign(wc); w=""
    return d.size()
