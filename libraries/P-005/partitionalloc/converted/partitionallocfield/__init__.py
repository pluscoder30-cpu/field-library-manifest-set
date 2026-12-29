import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""partitionalloc — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays — the allocation table is held as one ResidentArray in the holographic address spacing in the holographic store, re-synced on every mutation and read back for every lookup, free, realloc and stats; SIL-12 scalar values — the requested size enters as a WaveScalar and the bucket is resolved from the WaveScalar's reading by ratio against the bucket ladder; SIL-02 cache/expiry — allocation ordering is judged on the field clock: each allocation row carries its field-clock stamp and the table is read back in stamp order by the field clock's comparison. Guest values stay guest values (their classical limit): partition names are guest strings, carried by their index in the resident rows. Boundary: the documented PartitionAlloc allocation surface only; licence is the Chromium BSD-style header notice, no LICENSE file in the subtree, recorded exactly that."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
 stamp=_CLOCK.now(); _STAMPS.append(stamp); return stamp
def field_stamps(): return list(_STAMPS)
BUCKETS=[16,32,64,128,256,512,1024,2048,4096,8192,16384,32768,65536]
# One allocation row in the resident table, five resident values wide:
# handle, partition index, bucket, requested size, field-clock stamp.
_ROW=5
def _resolve_bucket(w):
 """Resolve the bucket from a WaveScalar's reading.

 The scalar is advanced (the waveform in motion, phi / phi^-1), its
 classical reading is taken, and it meets the ladder by ratio: the
 first rung whose WaveScalar reading stands at ratio >= 1 to the
 requested size's reading is the bucket. The returned bucket is read
 out of a WaveScalar of that rung.
 """
 wm=w.advance()
 n=int(wm.classical)
 if n<=0: raise ValueError("size must be positive")
 for b in BUCKETS:
  rung=WaveScalar(float(b)).advance()
  if rung.classical/wm.classical>=1.0:
   return int(rung.classical)
 pages=int(WaveScalar(float((n+65535)//65536)).classical)
 return int(WaveScalar(float(pages*65536)).classical)
def bucket_for_size(size):
 return _resolve_bucket(WaveScalar(float(size)))
class PartitionRoot:
 """The PartitionAlloc allocation surface: partitions, size buckets,
 allocate/free/realloc and bucket/partition lookup.

 The allocation table is the ResidentArray `self._table` and nothing
 else: there is no plain dict of allocations beside it. Every lookup
 and every stats figure is read back from the resident form
 (to_list() at the boundary); every mutation rebuilds and re-syncs
 the ResidentArray from the rows read out of it.
 """
 def __init__(self,partitions=("default",)):
  if not partitions: raise ValueError("at least one partition")
  self.partitions=list(partitions); self._table=ResidentArray([]); self._next=1
 def _rows(self):
  flat=self._table.to_list()
  rows=[tuple(flat[i:i+_ROW]) for i in range(0,len(flat),_ROW)]
  # Allocation ordering is carried by the field-clock stamps in
  # the rows themselves, compared on the field clock's comparison.
  rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[4],y[4])))
  return rows
 def _sync(self,rows):
  self._table=ResidentArray([float(v) for row in rows for v in row])
 def _find(self,handle):
  h=float(handle)
  for row in self._rows():
   if row[0]==h: return row
  return None
 def allocate(self,size,partition="default"):
  if partition not in self.partitions: raise ValueError("unknown partition")
  stamp=_stamp()
  w=WaveScalar(float(size))
  b=_resolve_bucket(w); requested=int(w.classical)
  pidx=int(WaveScalar(float(self.partitions.index(partition))).classical)
  h=int(WaveScalar(float(self._next)).classical); self._next+=1
  rows=self._rows(); rows.append((float(h),float(pidx),float(b),float(requested),float(stamp))); self._sync(rows)
  return h
 def free(self,h):
  rows=self._rows()
  kept=[row for row in rows if row[0]!=float(int(h))]
  if len(kept)==len(rows): return False
  self._sync(kept); return True
 def realloc(self,h,size):
  rec=self._find(int(h))
  if rec is None: return None
  w=WaveScalar(float(size)); b=_resolve_bucket(w); requested=int(w.classical)
  rows=[(row[0],row[1],float(b),float(requested),row[4]) if row[0]==rec[0] else row for row in self._rows()]
  self._sync(rows); return int(h)
 def bucket_of(self,h):
  rec=self._find(int(h)); return int(rec[2]) if rec else None
 def partition_of(self,h):
  rec=self._find(int(h)); return self.partitions[int(rec[1])] if rec else None
 def stats(self):
  rows=self._rows()
  allocated=int(ResidentArray([row[2] for row in rows]).sum())
  per={}
  for pidx in sorted({int(row[1]) for row in rows}):
   per[self.partitions[pidx]]=int(ResidentArray([row[2] for row in rows if int(row[1])==pidx]).sum())
  live=int(WaveScalar(float(len(rows))).classical)
  return {"allocated":allocated,"live":live,"per_partition":per,"partitions":list(self.partitions)}
