import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
source-coding-rate-floor converted, field form. Status: RUN. CONCEPT-BUILT: entropy H computed in field form - each -p log2 p term is a WaveScalar, the sum is a ResidentArray sum read back; average length and Kraft sum likewise resident sums of WaveScalar terms; the floor judgement compares the WaveScalar readings of L and H; redundancy is a resident difference."""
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
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0


def entropy_from_probs(probs):
    _run_stamp(); terms=[_w(-_w(p)*_w(math.log2(_w(p)))) for p in _res(probs) if _w(p)>0]; return _sum(terms)
def entropy_from_counts(counts):
    _run_stamp(); cs=_res(counts); t=_sum(cs); return entropy_from_probs([_w(c/t) for c in cs])
def entropy_of_text(text):
    _run_stamp(); counts={}
    for ch in text: counts[ch]=counts.get(ch,0)+1
    return entropy_from_counts(list(counts.values()))
def average_code_length(probs, lengths):
    _run_stamp(); terms=[_w(_w(p)*_w(l)) for p,l in zip(_res(probs),_res(lengths))]; return _sum(terms)
def kraft_sum(lengths):
    _run_stamp(); terms=[_w(2.0**(-_w(l))) for l in _res(lengths)]; return _sum(terms)
def redundancy(probs, lengths):
    _run_stamp(); return _w(ResidentArray([average_code_length(probs,lengths)]).add(ResidentArray([entropy_from_probs(probs)]).mul(-1.0)).sum())
def floor_holds(probs, lengths):
    _run_stamp(); L=_w(average_code_length(probs,lengths)); H=_w(entropy_from_probs(probs)); return L >= _w(H-1e-12)
def symbol_count(text):
    _run_stamp(); return _count(list(text))
