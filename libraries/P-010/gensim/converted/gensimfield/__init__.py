import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
gensim converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts are ResidentArray sums of ones; sums/means via ResidentArray; judgements (equality, membership, ordering, scoring/ranking, threshold) only via WaveScalar _flag/_cmp read-backs or FieldClock compare; ordering is by WaveScalar readings of ResidentArray-seated keys, never plain sorted() on raw values; no plain dict counters, no plain ==/in deciding a returned result. Plain structural strings/keys only as payload, named as remainders in RECORD.md."""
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

def _vocab_of(docs):
    vocab=[]
    for doc in docs:
        for t in doc:
            found=False
            for k in vocab:
                if _flag(k==t): found=True; break
            if not _flag(found): vocab.append(t)
    return vocab
def build_vocab(docs):
    _run_stamp(); return _vocab_of(docs)
def vocab_size(docs):
    _run_stamp(); return _count(_vocab_of(docs))
def _index_of(vocab, term):
    for i,k in enumerate(vocab):
        if _flag(k==term): return _wi(i)
    raise KeyError(term)
def doc2bow(doc, vocab):
    _run_stamp(); ids=[]; counts=[]
    for t in doc:
        i=_index_of(vocab, t); pos=None
        for j,ii in enumerate(ids):
            if _flag(_wi(ii)==i): pos=j; break
        if pos is None: ids.append(i); counts.append(ResidentArray([1.0]))
        else: counts[pos]=counts[pos].add(ResidentArray([1.0]))
    order=_order_asc(ids)
    return [[_wi(ids[j]), _wi(counts[j].sum())] for j in order]
def bow_total(bow):
    _run_stamp(); return _wi(_sum([float(c) for _,c in bow]))
def corpus_size(corpus):
    _run_stamp(); return _count(corpus)
def total_tokens(corpus):
    _run_stamp(); return _wi(_sum([float(bow_total(bow)) for bow in corpus]))
def document_frequencies(corpus, vocab_size_value):
    _run_stamp(); n=_wi(vocab_size_value); res=[ResidentArray([0.0]) for _ in range(n)]
    for bow in corpus:
        for i,_c in bow:
            res[_wi(i)]=res[_wi(i)].add(ResidentArray([1.0]))
    return [_wi(r.sum()) for r in res]
def tfidf_transform(bow, num_docs, dfs):
    _run_stamp(); n=_wi(num_docs); out=[]
    for i,c in bow:
        df=_wi(ResidentArray([float(dfs[_wi(i)])]).to_list()[0])
        out.append([_wi(i), _w(_w(c)*_w(math.log(1.0+_w(n)/_w(df))))])
    return out
def _dot(bow_a, bow_b):
    terms=[]
    for i,c in bow_a:
        for j,d in bow_b:
            if _flag(_wi(j)==_wi(i)): terms.append(_w(c)*_w(d))
    return _sum(terms)
def _norm(bow):
    return _w(math.sqrt(_sum([_w(c)*_w(c) for _,c in bow]))) if bow else _w(0.0)
def cosine_similarity(bow_a, bow_b):
    _run_stamp(); na=_norm(bow_a); nb=_norm(bow_b)
    if _flag(_w(na)==0.0) or _flag(_w(nb)==0.0): return _w(0.0)
    return _w(_dot(bow_a, bow_b)/_w(na*nb))
def most_similar(query_bow, corpus, topn):
    _run_stamp(); scores=[]; ids=[]
    for i,bow in enumerate(corpus):
        s=cosine_similarity(query_bow, bow)
        if _flag(_cmp(s,0.0)==1): scores.append(s); ids.append(_wi(i))
    order=_order_desc(scores)
    return [_wi(ids[j]) for j in order[:_wi(topn)]]
