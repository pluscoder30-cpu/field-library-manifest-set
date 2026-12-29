import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""pmdk — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays — stored values stand WHOLE in ResidentArrays in the holographic store (every byte of every value, in a resident data array, with a resident index array of handle / field-clock stamp / offset / length rows); SIL-02 cache/expiry — ordering is taken from field-clock stamps compared through the clock road; SIL-12 scalar values — sizes and handles pass through WaveScalar. Every read, flush, persist, recover and stats figure is a read-back from the resident form; there is no plain-bytes shadow store. Boundary: the PMDK documented surface across its libraries at the kit label; no claim that real persistent-memory hardware is driven."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
 s=_CLOCK.now(); _STAMPS.append(s); return s
LIBRARIES=["libpmem","libpmem2","libpmemobj","libpmemblk","libpmemlog","libpmempool"]
# One index row in the resident index array, four resident values wide:
# handle, field-clock stamp, offset into the resident data array, length.
# The stored value itself stands whole in the resident data array —
# every byte of it, as one resident value per byte.
_ROW=4
class PersistentPool:
 def __init__(self,name,capacity=64):
  if int(capacity)<1: raise ValueError("capacity starts at 1")
  self.name=str(name); self.capacity=int(capacity); self._next=1
  self._live_idx=ResidentArray([]); self._live_data=ResidentArray([])
  self._per_idx=ResidentArray([]); self._per_data=ResidentArray([])
 # -- resident store: the only place stored values live -----------------
 def _rows(self,idx):
  flat=idx.to_list()
  return [tuple(flat[i:i+_ROW]) for i in range(0,len(flat),_ROW)]
 def _entries(self,idx,data):
  # Read a store back from its resident form: index rows from the
  # resident index array, value bytes from the resident data array.
  payload=data.to_list()
  out=[]
  for h,s,off,ln in self._rows(idx):
   o=int(off); n=int(ln)
   out.append((int(h),float(s),bytes(int(payload[o+i]) for i in range(n))))
  return out
 def _sync(self,which,entries):
  # Land entries in the resident form, ordered by their field-clock
  # stamps compared through the clock road's own compare.
  ordered=sorted(entries,key=_cmp_to_key(lambda a,b: _clock_compare(a[1],b[1])))
  flat_idx=[]; flat_data=[]; off=0
  for h,s,val in ordered:
   flat_idx.extend([float(h),float(s),float(off),float(len(val))])
   flat_data.extend(float(b) for b in val); off+=len(val)
  if which=="live":
   self._live_idx=ResidentArray(flat_idx); self._live_data=ResidentArray(flat_data)
  else:
   self._per_idx=ResidentArray(flat_idx); self._per_data=ResidentArray(flat_data)
 def _live_entries(self): return self._entries(self._live_idx,self._live_data)
 def _per_entries(self): return self._entries(self._per_idx,self._per_data)
 def _find(self,entries,h):
  for e in entries:
   if e[0]==int(h): return e
  return None
 # -- surface -------------------------------------------------------------
 def allocate(self,data):
  stamp=_stamp()
  vals=[float(b) for b in bytes(data)]
  n=int(WaveScalar(float(len(vals))).classical)
  payload=bytes(int(v) for v in vals[:n])
  entries=self._live_entries()
  if len(entries)>=self.capacity: raise MemoryError("pool full")
  h=int(WaveScalar(float(self._next)).classical); self._next+=1
  entries.append((h,stamp,payload)); self._sync("live",entries); return h
 def read(self,h):
  e=self._find(self._live_entries(),h)
  return None if e is None else e[2]
 def write(self,h,data):
  entries=self._live_entries(); e=self._find(entries,h)
  if e is None: raise KeyError(h)
  _stamp()
  entries[entries.index(e)]=(e[0],e[1],bytes(data)); self._sync("live",entries)
 def delete(self,h):
  entries=self._live_entries(); e=self._find(entries,h)
  if e is not None:
   entries.remove(e); self._sync("live",entries)
  per=self._per_entries(); pe=self._find(per,h)
  if pe is not None:
   per.remove(pe); self._sync("per",per)
  return e is not None
 def flush(self,h):
  e=self._find(self._live_entries(),h)
  if e is None: raise KeyError(h)
  per=self._per_entries(); pe=self._find(per,h)
  if pe is not None:
   per[per.index(pe)]=(pe[0],pe[1],e[2])
  else:
   per.append((e[0],_stamp(),e[2]))
  self._sync("per",per)
 def persist(self):
  per=self._per_entries()
  for e in self._live_entries():
   pe=self._find(per,e[0])
   if pe is not None:
    per[per.index(pe)]=(pe[0],pe[1],e[2])
   else:
    per.append((e[0],_stamp(),e[2]))
  self._sync("per",per)
  return len(self._per_idx)//_ROW
 def is_persisted(self,h):
  pe=self._find(self._per_entries(),h); le=self._find(self._live_entries(),h)
  return pe is not None and le is not None and pe[2]==le[2]
 def recover(self):
  return {h:val for h,s,val in self._per_entries()}
 def stats(self):
  return {"live":len(self._live_idx)//_ROW,"persisted":len(self._per_idx)//_ROW,"capacity":self.capacity,"name":self.name}
