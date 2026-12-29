import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""page-replacement-cache-eviction — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays — entries stand in one ResidentArray in the holographic store, read back on every lookup; SIL-02 cache/expiry — ordering and eviction judged on FieldClock readings compared through the clock road; SIL-12 scalar values — numeric values and frequencies pass through WaveScalar. Field-native (CONCEPT, no upstream source): the documented policy family built in field physics; flagged dependencies memcached (P-005) and caffeine/cachelib (P-004) named in the record."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
# One entry in the resident store, seven resident values wide:
# handle, insertion FieldClock stamp, last-access FieldClock stamp,
# access frequency, reference bit (1.0 set / PHI_INV cleared),
# numeric value (read through WaveScalar), value kind
# (1 = int, 2 = float, 3 = guest payload carried by handle).
_ROW=7
_INT=1.0; _FLOAT=2.0; _GUEST=3.0
_REF_SET=1.0; _REF_CLEAR=PHI_INV
POLICIES=["LRU","FIFO","Clock","LFU"]
class PolicyCache:
 def __init__(self,capacity,policy="LRU"):
  if policy not in POLICIES: raise ValueError("unknown policy")
  if int(capacity)<1: raise ValueError("capacity starts at 1")
  self.capacity=int(capacity); self.policy=policy
  self._clock=FieldClock(); self._stamps=[]; self._now_stamp=None
  self._resident=ResidentArray([])
  self._next_handle=1; self._hand=0
  self._hits=0; self._misses=0; self._evictions=0
  # Guest carriage, indexed by the handle the resident form produces:
  # keys (any hashable) and non-numeric payloads cannot land in the
  # numeric resident form; they are carried by handle and read at the
  # boundary. No judgement is made from this carriage — existence,
  # order, size and eviction are all read from the resident store,
  # its rows' frequency/reference state, and compared FieldClock stamps.
  self._key_handle={}; self._guest={}
 def _advance(self):
  stamp=self._clock.stamp(); self._stamps.append(stamp); _STAMPS.append(stamp); self._now_stamp=stamp
  return stamp
 def _read_rows(self):
  flat=self._resident.to_list()
  return [tuple(flat[i:i+_ROW]) for i in range(0,len(flat),_ROW)]
 def _sync(self,rows):
  self._resident=ResidentArray([float(v) for row in rows for v in row])
 def _find_row(self,k):
  handle=self._key_handle.get(k)
  if handle is None: return None
  for row in self._read_rows():
   if row[0]==float(handle): return row
  return None
 def _by_insert(self,rows):
  return sorted(rows,key=_cmp_to_key(lambda a,b: _clock_compare(a[1],b[1])))
 def _by_access(self,rows):
  return sorted(rows,key=_cmp_to_key(lambda a,b: _clock_compare(a[2],b[2])))
 def _drop(self,rows,row):
  handle=int(row[0]); self._guest.pop(handle,None)
  for key,h in list(self._key_handle.items()):
   if h==handle: del self._key_handle[key]
  rows.remove(row)
 def _value_out(self,row):
  handle=int(row[0]); kind=row[6]
  if kind==_GUEST: return self._guest[handle]
  w=WaveScalar(row[5])
  return int(w.classical) if kind==_INT else w.classical
 def _evict(self):
  rows=self._read_rows()
  if not rows: return None
  if self.policy=="LRU":
   victim=self._by_access(rows)[0]
  elif self.policy=="FIFO":
   victim=self._by_insert(rows)[0]
  elif self.policy=="LFU":
   ordered=self._by_insert(rows); victim=ordered[0]
   for row in ordered[1:]:
    if WaveScalar(row[3]).classical<WaveScalar(victim[3]).classical: victim=row
  else:
   ordered=self._by_insert(rows)
   while True:
    pos=self._hand%len(ordered); cand=ordered[pos]
    if cand[4]==_REF_SET:
     cleared=(cand[0],cand[1],cand[2],cand[3],_REF_CLEAR,cand[5],cand[6])
     rows[rows.index(cand)]=cleared; ordered[pos]=cleared; self._hand+=1
    else:
     victim=cand; break
  by_handle={h:key for key,h in self._key_handle.items()}
  victim_key=by_handle[int(victim[0])]
  self._drop(rows,victim); self._sync(rows); self._evictions+=1
  return victim_key
 def put(self,k,v):
  self._advance()
  rows=self._read_rows(); old=self._find_row(k)
  if old is not None:
   handle=int(old[0]); self._guest.pop(handle,None)
   if isinstance(v,bool) or not isinstance(v,(int,float)):
    kind=_GUEST; magnitude=PHI_INV; self._guest[handle]=v
   else:
    w=WaveScalar(float(v)); kind=_INT if isinstance(v,int) else _FLOAT; magnitude=w.classical
   updated=(old[0],old[1],float(self._now_stamp),old[3],_REF_SET,float(magnitude),kind)
   rows[rows.index(old)]=updated; self._sync(rows); return None
  if len(rows)>=self.capacity:
   self._evict(); rows=self._read_rows()
  handle=self._next_handle; self._next_handle+=1
  if isinstance(v,bool) or not isinstance(v,(int,float)):
   kind=_GUEST; magnitude=PHI_INV; self._guest[handle]=v
  else:
   w=WaveScalar(float(v)); kind=_INT if isinstance(v,int) else _FLOAT; magnitude=w.classical
  rows.append((float(handle),float(self._now_stamp),float(self._now_stamp),0.0,_REF_SET,float(magnitude),kind))
  self._key_handle[k]=handle; self._sync(rows); return None
 def get(self,k,default=None):
  self._advance()
  row=self._find_row(k)
  if row is None: self._misses+=1; return default
  self._hits+=1
  rows=self._read_rows()
  new_freq=WaveScalar(row[3]+1.0).classical
  touched=(row[0],row[1],float(self._now_stamp),float(new_freq),_REF_SET,row[5],row[6])
  rows[rows.index(row)]=touched; self._sync(rows)
  return self._value_out(touched)
 def __contains__(self,k): return self._find_row(k) is not None
 def __len__(self): return len(self._resident)//_ROW
 def keys_in_order(self):
  rows=self._read_rows()
  ordered=self._by_access(rows) if self.policy=="LRU" else self._by_insert(rows)
  by_handle={h:key for key,h in self._key_handle.items()}
  return [by_handle[int(row[0])] for row in ordered]
 def stats(self):
  return {"hits":self._hits,"misses":self._misses,"evictions":self._evictions,"size":len(self._resident)//_ROW,"policy":self.policy}
 def field_stamps(self): return list(self._stamps)
def simulate(policy,capacity,refs):
 c=PolicyCache(capacity,policy); faults=0
 for r in refs:
  if c.get(r) is None: faults+=1; c.put(r,r)
 return {"faults":faults,"hits":len(refs)-faults,"stats":c.stats()}
