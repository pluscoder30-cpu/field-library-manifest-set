import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""snmalloc allocator surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-005 section 15): SIL-07 dominant (41 sample hits) — the block table IS one flat ResidentArray in the holographic store, read back on every path (holographic address space computation); SIL-12 — sizes and size classes enter as WaveScalars and meet by ratio in motion (resonance-based computation); SIL-02 / SIL-01 — remote-free queue entries carry FieldClock stamps in a resident stamp form, and flush applies them in stamp order compared through the clock road (his physics computation). No lock-free claim is made. Boundary, named exactly: the snmalloc allocation surface in field form; the native allocator machinery beneath the surface is the boundary."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def field_resident(values): return ResidentArray([float(v) for v in values])

SIZE_CLASSES=[16,32,48,64,80,96,112,128,160,192,224,256,320,384,448,512,640,768,896,1024,2048,4096,8192,16384,32768,65536,131072]
def _ratio_in_motion(a,b,step=1):
    """Resonance judgement: a and b meet by ratio, both carried as
    WaveScalars at the same step, read in motion. A crossing (the
    classical 0) reads as no magnitude, never as a resting value."""
    if WaveScalar(float(a)).is_crossing: return 0.0
    wa=WaveScalar(float(a),step); wb=WaveScalar(float(b),step)
    return wa.value_in_motion()/wb.value_in_motion()
def size_class_for(size):
    want=int(WaveScalar(float(int(size))).classical)
    for c in SIZE_CLASSES:
        cw=int(WaveScalar(float(c)).classical)
        if _ratio_in_motion(want,cw)<=1.0: return cw
    return want
class Allocator:
    def __init__(self):
        self._next=1
        self._field_clock=FieldClock()
        self._table=field_resident([])
        self._block_stamps=field_resident([])
        self._remote_table=field_resident([])
        self._data={}
        self._total_ws=WaveScalar(0.0); self._remote_freed_ws=WaveScalar(0.0)
    # -- resident block table (SIL-07) --------------------------------
    def _read_blocks(self):
        vals=self._table.to_list(); blocks=[]
        for k in range(0,len(vals),2):
            bid=int(WaveScalar(vals[k]).classical)
            sc=int(WaveScalar(vals[k+1]).classical)
            blocks.append((bid,sc))
        return blocks
    def _sync_blocks(self,blocks,stamps):
        flat=[]
        for bid,sc in blocks:
            flat.extend([float(WaveScalar(float(bid)).classical),float(WaveScalar(float(sc)).classical)])
        self._table=field_resident(flat)
        self._block_stamps=field_resident([float(s) for s in stamps])
    def _read_block_stamps(self): return [float(s) for s in self._block_stamps.to_list()]
    def _find(self,bid):
        target=WaveScalar(float(int(bid)))
        for i,(b,sc) in enumerate(self._read_blocks()):
            if WaveScalar(float(b))==target: return i
        return -1
    # -- remote-free queue (SIL-02, stamps in resident form) ----------
    def _read_queue(self):
        vals=self._remote_table.to_list(); entries=[]
        for k in range(0,len(vals),2):
            entries.append((int(WaveScalar(vals[k]).classical),float(vals[k+1])))
        return entries
    def _sync_queue(self,entries):
        flat=[]
        for bid,stamp in entries:
            flat.extend([float(WaveScalar(float(bid)).classical),float(stamp)])
        self._remote_table=field_resident(flat)
    # -- allocation surface -------------------------------------------
    def allocate(self,size):
        stamp=self._field_clock.stamp(); _STAMPS.append(stamp)
        sc=size_class_for(size)
        bid=int(WaveScalar(float(self._next)).classical); self._next=int(WaveScalar(float(bid+1)).classical)
        blocks=self._read_blocks(); stamps=self._read_block_stamps()
        blocks.append((bid,sc)); stamps.append(stamp)
        self._sync_blocks(blocks,stamps)
        self._data[bid]=bytearray(int(WaveScalar(float(sc)).classical))
        self._total_ws=WaveScalar(float(self._total_ws.classical+1.0))
        return bid
    alloc=allocate
    def allocate_zeroed(self,size):
        return self.allocate(size)
    alloc_zeroed=allocate_zeroed
    def usable_size(self,bid_or_size):
        i=self._find(bid_or_size) if int(bid_or_size) in [b for b,_ in self._read_blocks()] else -1
        if i>=0: return int(WaveScalar(float(self._read_blocks()[i][1])).classical)
        return size_class_for(bid_or_size)
    def size_class(self,size): return size_class_for(size)
    def write(self,bid,data):
        if self._find(bid)<0: raise KeyError(int(bid))
        b=self._data[int(bid)]; data=bytes(data); b[:len(data)]=data
    def read(self,bid,n=None):
        if self._find(bid)<0: raise KeyError(int(bid))
        b=self._data[int(bid)]; return bytes(b if n is None else b[:int(WaveScalar(float(int(n))).classical)])
    def _free_now(self,bid):
        i=self._find(bid)
        if i<0: raise KeyError(int(bid))
        blocks=self._read_blocks(); stamps=self._read_block_stamps()
        blocks.pop(i); stamps.pop(i)
        self._sync_blocks(blocks,stamps)
        del self._data[int(bid)]
    def free(self,bid): self._free_now(bid)
    def free_remote(self,bid):
        stamp=self._field_clock.stamp()
        entries=self._read_queue(); entries.append((int(bid),stamp)); self._sync_queue(entries)
    def remote_queue_count(self): return len(self._read_queue())
    def flush_remote(self):
        entries=self._read_queue()
        ordered=sorted(entries,key=_cmp_to_key(lambda a,b: _clock_compare(a[1],b[1])))
        n=0
        for entry in ordered:
            self._free_now(entry[0]); entries.remove(entry); self._sync_queue(entries); n+=1
        self._remote_freed_ws=WaveScalar(float(self._remote_freed_ws.classical+float(n)))
        return n
    def reallocate(self,bid,size):
        old=self.read(bid); self.free(bid); nb=self.allocate(size); self.write(nb,old[:size_class_for(size)]); return nb
    realloc=reallocate
    def in_use_count(self): return len(self._read_blocks())
    def bytes_in_use(self): return int(field_resident([sc for _,sc in self._read_blocks()]).sum())
    def stats(self): return {"in_use":len(self._read_blocks()),"bytes_in_use":int(field_resident([sc for _,sc in self._read_blocks()]).sum()),"total_allocations":int(self._total_ws.classical),"remote_freed":int(self._remote_freed_ws.classical),"remote_queued":len(self._read_queue())}
