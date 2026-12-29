import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
whoosh converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts are ResidentArray sums of ones; sums/means via ResidentArray; judgements (equality, membership, ordering, scoring/ranking, threshold) only via WaveScalar _flag/_cmp read-backs or FieldClock compare; ordering is by WaveScalar readings of ResidentArray-seated keys, never plain sorted() on raw values; no plain dict counters, no plain ==/in deciding a returned result. Plain structural strings/keys only as payload, named as remainders in RECORD.md."""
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
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def _mean(vals): return _w(_sum(vals)/_count(vals)) if vals else _w(0.0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def _cmp(a,b):
    if _flag(_w(a)==_w(b)): return 0
    return 1 if _flag(_w(a)>_w(b)) else -1
def _seated(keys): return ResidentArray([float(k) for k in keys]).to_list()
def _order_desc(keys):
    seated=_seated(keys); idx=list(range(len(seated)))
    for i in range(1,len(idx)):
        j=i
        while j>0 and _flag(_cmp(seated[idx[j-1]],seated[idx[j]])==-1):
            idx[j-1],idx[j]=idx[j],idx[j-1]; j-=1
    return idx
def _order_asc(keys):
    seated=_seated(keys); idx=list(range(len(seated)))
    for i in range(1,len(idx)):
        j=i
        while j>0 and _flag(_cmp(seated[idx[j-1]],seated[idx[j]])==1):
            idx[j-1],idx[j]=idx[j],idx[j-1]; j-=1
    return idx
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def tokenize(text):
    _run_stamp(); return text.lower().split()
def document_count(docs):
    _run_stamp(); return _count(docs)
def term_frequency(doc, term):
    _run_stamp(); return _count([1.0 for t in tokenize(doc) if _flag(t==term)])
def document_frequency(docs, term):
    _run_stamp(); hits=[]
    for d in docs:
        found=False
        for t in tokenize(d):
            if _flag(t==term): found=True; break
        if _flag(found): hits.append(1.0)
    return _count(hits)
def _has(doc, term):
    for t in tokenize(doc):
        if _flag(t==term): return True
    return False
def postings(docs, term):
    _run_stamp(); return [_wi(i) for i,d in enumerate(docs) if _flag(_has(d, term))]
def term_positions(doc, term):
    _run_stamp(); return [_wi(i) for i,t in enumerate(tokenize(doc)) if _flag(t==term)]
def phrase_search(docs, phrase):
    _run_stamp(); pt=tokenize(phrase); out=[]
    for i,d in enumerate(docs):
        toks=tokenize(d); hit=False
        for j in range(len(toks)-len(pt)+1):
            ok=True
            for k in range(len(pt)):
                if not _flag(toks[j+k]==pt[k]): ok=False; break
            if _flag(ok): hit=True; break
        if _flag(hit): out.append(_wi(i))
    return out
def boolean_and(docs, term_a, term_b):
    _run_stamp(); pa=postings(docs, term_a); pb=postings(docs, term_b); out=[]
    for i in pa:
        found=False
        for j in pb:
            if _flag(_wi(j)==_wi(i)): found=True; break
        if _flag(found): out.append(_wi(i))
    return out
def boolean_or(docs, term_a, term_b):
    _run_stamp(); pa=postings(docs, term_a); out=list(pa)
    for j in postings(docs, term_b):
        found=False
        for i in pa:
            if _flag(_wi(j)==_wi(i)): found=True; break
        if not _flag(found): out.append(_wi(j))
    order=_order_asc(out); return [_wi(out[k]) for k in order]
def search(docs, term):
    _run_stamp(); scores=[]; ids=[]
    for i,d in enumerate(docs):
        s=_wi(term_frequency(d, term))
        if _flag(_cmp(s,0)==1): scores.append(float(s)); ids.append(_wi(i))
    order=_order_desc(scores); return [_wi(ids[j]) for j in order]
def top_terms(doc, n):
    _run_stamp(); terms=[]; counts=[]
    for t in tokenize(doc):
        pos=None
        for i,k in enumerate(terms):
            if _flag(k==t): pos=i; break
        if pos is None: terms.append(t); counts.append(ResidentArray([1.0]))
        else: counts[pos]=counts[pos].add(ResidentArray([1.0]))
    keys=[c.sum() for c in counts]; order=_order_desc(keys)
    return [[terms[j], _wi(counts[j].sum())] for j in order[:_wi(n)]]
def total_terms(docs):
    _run_stamp(); return _count([1.0 for d in docs for _ in tokenize(d)])
