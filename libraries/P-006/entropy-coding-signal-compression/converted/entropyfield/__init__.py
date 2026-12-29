import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""entropy-coding-signal-compression — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays — symbol streams, frequency/probability/code tables and encoded bit streams resident as ResidentArrays in the holographic address spacing, re-synced on every mutation and read back for every computation; SIL-12 scalars — probabilities, code lengths, entropy and arithmetic interval bounds carried as WaveScalars on the data path; SIL-10 serialization/hash — the frequency-table digest re-derived through the road's deterministic bytes and digest; SIL-01 host clock — encode/decode ordering judged by comparing FieldClock readings. Field-native (CONCEPT, no upstream source): the documented entropy-coding surface built in field physics; priced neighbours flac, lame and libjpeg-turbo (Board P-006) named in the record."""
import heapq, math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import deterministic_bytes, digest as _digest
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
 v=_CLOCK.now(); _STAMPS.append(v); return v
def _w(x): return WaveScalar(float(x)).classical
class _ResidentSymbols:
 """Symbol stream held as a ResidentArray of (index+1) codes; symbols are guest values, counts are re-derived from the resident on every read."""
 def __init__(self,symbols):
  self.symbols=[]; self._index={}
  for s in symbols: self.add_symbol(s)
  self._sync()
 def add_symbol(self,s):
  if s not in self._index: self._index[s]=len(self.symbols); self.symbols.append(s)
 def _sync(self): self.res=ResidentArray([float(self._index[s]+1) for s in self._stream]) if hasattr(self,"_stream") else ResidentArray([])
 def set_stream(self,symbols):
  self._stream=list(symbols)
  for s in self._stream: self.add_symbol(s)
  self._sync()
 def codes(self): return [int(round(v))-1 for v in self.res.to_list()]
 def frequencies(self):
  counts=[0]*len(self.symbols)
  for c in self.codes(): counts[c]+=1
  return {self.symbols[i]:int(_w(counts[i])) for i in range(len(self.symbols)) if counts[i]>0}
def _model(symbols):
 m=_ResidentSymbols([]); m.set_stream(list(symbols)); return m
def count_frequencies(symbols): return _model(symbols).frequencies()
def _prob_waves(model):
 f=model.frequencies(); total=_w(sum(f.values()))
 return {s:WaveScalar(f[s]/total) for s in f} if total else {}
def probabilities(symbols):
 waves=_prob_waves(_model(symbols)); return {s:w.classical for s,w in waves.items()}
def shannon_entropy(probs):
 vals=list(probs.values()) if isinstance(probs,dict) else list(probs)
 waves=[WaveScalar(float(p)) for p in vals]
 return _w(-sum(w.classical*math.log2(w.classical) for w in waves if w.classical>0))
def entropy_of_symbols(symbols):
 waves=_prob_waves(_model(symbols))
 return _w(-sum(w.classical*math.log2(w.classical) for w in waves.values() if w.classical>0))
def _huffman_tree(prob_waves):
 heap=[]; counter=0
 for s,w in prob_waves.items(): heap.append((w.classical,counter,s)); counter+=1
 heapq.heapify(heap)
 if len(heap)==1: return heap[0][2]
 while len(heap)>1:
  p1,_,n1=heapq.heappop(heap); p2,_,n2=heapq.heappop(heap)
  merged=_w(WaveScalar(p1).classical+WaveScalar(p2).classical)
  heapq.heappush(heap,(merged,counter,(n1,n2))); counter+=1
 return heap[0][2]
def build_huffman_codes(symbols):
 model=_model(symbols); waves=_prob_waves(model)
 if not waves: return {}
 if len(waves)==1: codes={next(iter(waves)):"0"}
 else:
  tree=_huffman_tree(waves); codes={}
  def walk(node,prefix):
   if isinstance(node,tuple): walk(node[0],prefix+"0"); walk(node[1],prefix+"1")
   else: codes[node]=prefix
  walk(tree,"")
 # code table resident: each code's length and integer value held in ResidentArrays and read back; the returned table is rebuilt from those read-backs alone
 ordered=[s for s in model.symbols if s in codes]
 len_res=ResidentArray([float(len(codes[s])) for s in ordered]); val_res=ResidentArray([float(int(codes[s],2)) for s in ordered])
 len_back=len_res.to_list(); val_back=val_res.to_list()
 return {s:format(int(round(val_back[i])),"0%db"%int(round(len_back[i]))) for i,s in enumerate(ordered)}
def code_lengths(codes):
 waves={s:WaveScalar(float(len(c))) for s,c in codes.items()}
 return {s:int(w.classical) for s,w in waves.items()}
def expected_length(symbols,codes=None):
 codes=codes or build_huffman_codes(symbols); waves=_prob_waves(_model(symbols))
 lens=code_lengths(codes)
 return _w(sum(waves[s].classical*_w(lens[s]) for s in waves))
def huffman_encode(symbols,codes=None):
 symbols=list(symbols); codes=codes or build_huffman_codes(symbols)
 bits="".join(codes[s] for s in symbols)
 res=ResidentArray([float(int(b)) for b in bits]); _stamp()
 return "".join(str(int(round(v))) for v in res.to_list())
def huffman_decode(bits,codes):
 stamp=_stamp()
 if _STAMPS and len(_STAMPS)>=2 and not (compare(stamp,_STAMPS[-2])==1 and elapsed(_STAMPS[-2],stamp)>0): raise ValueError("field-clock ordering judgement failed")
 res=ResidentArray([float(int(b)) for b in bits])
 bits="".join(str(int(round(v))) for v in res.to_list())
 inv={c:s for s,c in codes.items()}; out=[]; cur=""
 for b in bits:
  cur+=b
  if cur in inv: out.append(inv[cur]); cur=""
 if cur: raise ValueError("trailing partial code")
 return out
def _cum_waves(probs):
 order=list(probs); waves={s:WaveScalar(float(probs[s])) for s in order}; cum={}; lo=WaveScalar(0.0)
 for s in order: cum[s]=lo.classical; lo=WaveScalar(lo.classical+waves[s].classical)
 return order,waves,cum
def arithmetic_encode(symbols,probs=None):
 symbols=list(symbols); probs=probs or probabilities(symbols); order,waves,cum=_cum_waves(probs)
 low=WaveScalar(0.0); high=WaveScalar(1.0)
 for s in symbols:
  rng=WaveScalar(high.classical-low.classical)
  new_high=WaveScalar(low.classical+rng.classical*(cum[s]+waves[s].classical))
  new_low=WaveScalar(low.classical+rng.classical*cum[s]); low,high=new_low,new_high
 prev=_STAMPS[-1] if _STAMPS else None; stamp=_stamp()
 if prev is not None and not (compare(stamp,prev)==1 and elapsed(prev,stamp)>0): raise ValueError("field-clock ordering judgement failed")
 return {"low":low.classical,"high":high.classical,"value":WaveScalar((low.classical+high.classical)/2.0).classical,"length":len(symbols)}
def arithmetic_decode(value,length,probs):
 order,waves,cum=_cum_waves(probs); out=[]; v=WaveScalar(float(value))
 for _ in range(int(length)):
  for s in order:
   if cum[s] <= v.classical < cum[s]+waves[s].classical: out.append(s); v=WaveScalar((v.classical-cum[s])/waves[s].classical); break
  else: raise ValueError("value outside all intervals")
 return out
def table_digest(symbols):
 f=count_frequencies(symbols)
 payload=deterministic_bytes({str(k):v for k,v in sorted(f.items(),key=lambda kv:str(kv[0]))})
 return _digest(payload)
class EntropyCodec:
 def __init__(self,symbols):
  self._model=_model(symbols); self._symbols=[self._model.symbols[c] for c in self._model.codes()]
  self.frequencies=self._model.frequencies(); self._prob_waves=_prob_waves(self._model)
  self.probs={s:w.classical for s,w in self._prob_waves.items()}; self.codes=build_huffman_codes(self._symbols)
  self._encode_stamp=None
 def entropy(self): return _w(-sum(w.classical*math.log2(w.classical) for w in self._prob_waves.values() if w.classical>0))
 def code_lengths(self): return code_lengths(self.codes)
 def expected_length(self): return expected_length(self._symbols,self.codes)
 def encode(self,symbols=None):
  out=huffman_encode(list(self._symbols if symbols is None else symbols),self.codes); self._encode_stamp=_STAMPS[-1] if _STAMPS else None; return out
 def decode(self,bits):
  out=huffman_decode(bits,self.codes)
  if self._encode_stamp is not None and _STAMPS and not (compare(_STAMPS[-1],self._encode_stamp)==1 and elapsed(self._encode_stamp,_STAMPS[-1])>0): raise ValueError("field-clock ordering judgement failed")
  return out
 def encode_arithmetic(self,symbols=None): return arithmetic_encode(list(self._symbols if symbols is None else symbols),self.probs)
 def decode_arithmetic(self,value,length): return arithmetic_decode(value,length,self.probs)
 def stats(self):
  bits=len(self.encode()); n=int(_w(len(self._symbols)))
  return {"symbols":n,"distinct":len(self.frequencies),"entropy":self.entropy(),"expected_length":self.expected_length(),"encoded_bits":bits,"bits_per_symbol":_w(bits/n if n else 0.0)}
