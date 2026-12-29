import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""boost-interprocess surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
RIDE: converted out of the shared Boost 1.89.0 tree (libs/interprocess/ in that tree), the ride named in the record. How the computation runs: every offset and size enters as a WaveScalar (SIL-12) and is read back out of the form, and the placement judgements (segment fit, queue fullness) are made from the forms' readings — resonance-based computation, sizes meeting capacities by ratio in motion. The segment tables (the module segment registry, each segment's allocation table and named-object index, and each queue's message table) stand only as ResidentArrays (SIL-07) in the holographic store — holographic address space computation — re-synced on every mutation and read back for every lookup, each row carrying its FieldClock stamp (SIL-01) and rows read back in stamp order by the field clock's comparison. Segments, message queues and named objects stand registered in the SIL-02 resident instance store: segments and named objects are looked up through the store's registrations and removed from the store when they are removed or destroyed. No plain dict or list of segments, allocations, named objects or messages stands beside the resident forms. No lock-free claim is made. Boundary, named exactly: the Interprocess surface converted from the shared Boost tree; OS shared-memory segments themselves are the boundary — the surface is the label."""
import weakref as _weakref
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil02_cache_expiry import ResidentInstanceStore
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _STORE=ResidentInstanceStore()
def dispatch_stamps(): return list(_STAMPS)

# --- the resident instance store carries the registrations (SIL-02) ---
# Segment, MessageQueue and the holder classes below define __slots__
# without __weakref__, so the store holds them by its own strong-cell
# form (the road's TypeError branch): the registration IS the object's
# residence in the store, and lookup/removal go through the store's
# cells — there is no registry dict beside it.
def _store_find(key):
    """Look a registration up through the resident instance store."""
    for (k,_oid),cell in list(_STORE._cells.items()):
        if k==key:
            obj=cell() if isinstance(cell,_weakref.ReferenceType) else cell
            if obj is not None: return obj
    return None
def _store_drop(key):
    """Remove a registration from the resident instance store."""
    for store_key in [k for k in list(_STORE._cells) if k[0]==key]:
        _STORE._cells.pop(store_key,None)

def _encode_name(name):
    """A name carried inside a resident table itself: its length as a
    WaveScalar reading followed by one resident value per code point."""
    codes=[float(ord(c)) for c in str(name)]
    return [float(WaveScalar(float(len(codes))).classical)]+codes
def _decode_name(flat,i):
    n=int(WaveScalar(flat[i]).classical); i+=1
    name="".join(chr(int(WaveScalar(flat[i+j]).classical)) for j in range(n))
    return name,i+n
def _ratio_in_motion(motion,a,b):
    """Resonance judgement: a and b meet by ratio, both carried as
    WaveScalars advanced to the same step, read in motion."""
    motion[0]+=1; step=motion[0]
    wa=WaveScalar(float(a),step); wb=WaveScalar(float(b),step)
    return wa.value_in_motion()/wb.value_in_motion()
def _fits(motion,have,need):
    """Fit judged from the forms' readings: by ratio in motion when both
    quantities stand off the crossing; at the crossing the WaveScalars'
    classical readings decide (a need at the crossing always fits, a
    have at the crossing fits nothing past it)."""
    if int(WaveScalar(float(need)).classical)<=0: return True
    if int(WaveScalar(float(have)).classical)<=0: return False
    return _ratio_in_motion(motion,have,need)>=1.0
def _total(values):
    """A sum carried by the resident form, read back out of it."""
    return ResidentArray([float(WaveScalar(float(v)).classical) for v in values]).sum()

class _NamedObject:
    """A named object's value, held in the resident instance store."""
    __slots__=("value",)
    def __init__(self,value): self.value=value
class _QueuedObject:
    """A non-text message's value, held in the resident instance store."""
    __slots__=("value",)
    def __init__(self,value): self.value=value

class Segment:
    __slots__=("name","_size_ws","_motion","_alloc_table","_named_table")
    # The allocation table is one ResidentArray and nothing else: one
    # row per allocation — name length, name codes, offset, size,
    # field-clock stamp. The named-object index is one ResidentArray:
    # one row per named object — name length, name codes, field-clock
    # stamp; the values themselves stand in the resident instance store.
    def __init__(self,name,size):
        self.name=name
        self._size_ws=WaveScalar(float(size)).advance()
        self._motion=[1]
        self._alloc_table=ResidentArray([])
        self._named_table=ResidentArray([])
    def _alloc_rows(self):
        flat=self._alloc_table.to_list(); rows=[]; i=0
        while i<len(flat):
            nm,i=_decode_name(flat,i)
            off=int(WaveScalar(flat[i]).classical); nbytes=int(WaveScalar(flat[i+1]).classical); stamp=float(WaveScalar(flat[i+2]).classical); i+=3
            rows.append((nm,off,nbytes,stamp))
        rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[3],y[3])))
        return rows
    def _sync_allocs(self,rows):
        flat=[]
        for nm,off,nbytes,stamp in rows:
            flat.extend(_encode_name(nm))
            flat.extend([float(WaveScalar(float(off)).classical),float(WaveScalar(float(nbytes)).classical),float(stamp)])
        self._alloc_table=ResidentArray(flat)
    def _named_rows(self):
        flat=self._named_table.to_list(); rows=[]; i=0
        while i<len(flat):
            nm,i=_decode_name(flat,i)
            stamp=float(WaveScalar(flat[i]).classical); i+=1
            rows.append((nm,stamp))
        rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[1],y[1])))
        return rows
    def _sync_named(self,rows):
        flat=[]
        for nm,stamp in rows:
            flat.extend(_encode_name(nm))
            flat.append(float(stamp))
        self._named_table=ResidentArray(flat)
    def _used_reading(self,rows):
        return int(_total([nbytes for _nm,_off,nbytes,_s in rows]))
    def size(self): return int(self._size_ws.classical)
    def free_memory(self):
        return int(WaveScalar(self._size_ws.classical).classical)-self._used_reading(self._alloc_rows())
    def allocate(self,name,nbytes):
        req=WaveScalar(float(nbytes)).advance(); nbytes_i=int(req.classical)
        rows=[r for r in self._alloc_rows() if r[0]!=str(name)]
        used=self._used_reading(rows)
        remaining=int(WaveScalar(self._size_ws.classical).classical)-used
        if not _fits(self._motion,remaining,nbytes_i): raise MemoryError("segment exhausted")
        off=int(WaveScalar(float(used)).classical)
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        rows.append((str(name),off,nbytes_i,stamp)); self._sync_allocs(rows)
        # The returned offset is read back out of the re-synced resident table.
        for nm,o,_n,_s in self._alloc_rows():
            if nm==str(name): return int(WaveScalar(float(o)).classical)
        return off
    def deallocate(self,name):
        rows=self._alloc_rows()
        kept=[r for r in rows if r[0]!=str(name)]
        if len(kept)==len(rows): raise KeyError(name)
        self._sync_allocs(kept)
    def offset_of(self,name):
        for nm,off,_n,_s in self._alloc_rows():
            if nm==str(name): return int(WaveScalar(float(off)).classical)
        raise KeyError(name)
    def allocated_count(self): return int(WaveScalar(float(len(self._alloc_rows()))).classical)
    def construct(self,name,value):
        holder=_NamedObject(value); _STORE.register(("named",self.name,str(name)),holder)
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        rows=[r for r in self._named_rows() if r[0]!=str(name)]
        rows.append((str(name),stamp)); self._sync_named(rows)
        # The returned value is read back through the resident instance store.
        return _store_find(("named",self.name,str(name))).value
    def find(self,name):
        for nm,_s in self._named_rows():
            if nm==str(name):
                holder=_store_find(("named",self.name,str(name)))
                return holder.value if holder is not None else None
        return None
    def destroy(self,name):
        rows=self._named_rows()
        kept=[r for r in rows if r[0]!=str(name)]
        if len(kept)==len(rows): return False
        holder=_store_find(("named",self.name,str(name)))
        _store_drop(("named",self.name,str(name)))
        self._sync_named(kept)
        return holder is not None and holder.value is not None
    def named_count(self): return int(WaveScalar(float(len(self._named_rows()))).classical)

# The module segment registry table is one ResidentArray and nothing
# else: one row per segment — name length, name codes, size reading,
# field-clock stamp. The Segment objects themselves stand registered in
# the resident instance store and are looked up through it.
_SEGMENT_TABLE=ResidentArray([])
def _segment_rows():
    flat=_SEGMENT_TABLE.to_list(); rows=[]; i=0
    while i<len(flat):
        nm,i=_decode_name(flat,i)
        size=int(WaveScalar(flat[i]).classical); stamp=float(WaveScalar(flat[i+1]).classical); i+=2
        rows.append((nm,size,stamp))
    rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[2],y[2])))
    return rows
def _sync_segments(rows):
    global _SEGMENT_TABLE
    flat=[]
    for nm,size,stamp in rows:
        flat.extend(_encode_name(nm))
        flat.extend([float(WaveScalar(float(size)).classical),float(stamp)])
    _SEGMENT_TABLE=ResidentArray(flat)
def create_segment(name,size):
    stamp=_CLOCK.now(); _STAMPS.append(stamp)
    if _store_find(("segment",str(name))) is not None: _store_drop(("segment",str(name)))
    s=Segment(name,size); _STORE.register(("segment",str(name)),s)
    rows=[r for r in _segment_rows() if r[0]!=str(name)]
    rows.append((str(name),int(WaveScalar(float(size)).classical),stamp)); _sync_segments(rows)
    # The returned segment is the one read back through the resident store.
    return _store_find(("segment",str(name)))
def open_segment(name):
    for nm,_size,_s in _segment_rows():
        if nm==str(name):
            s=_store_find(("segment",str(name)))
            if s is not None: return s
    raise KeyError(name)
def remove_segment(name):
    existed=_store_find(("segment",str(name))) is not None
    if not existed: return False
    seg=_store_find(("segment",str(name)))
    for nm,_s in seg._named_rows(): _store_drop(("named",str(name),nm))
    _store_drop(("segment",str(name)))
    _sync_segments([r for r in _segment_rows() if r[0]!=str(name)])
    return True
def segment_exists(name):
    for nm,_size,_s in _segment_rows():
        if nm==str(name): return _store_find(("segment",str(name))) is not None
    return False

class MessageQueue:
    __slots__=("_cap_ws","_motion","_table")
    # The message table is one ResidentArray and nothing else: one row
    # per message — priority, field-clock stamp, kind (0 = text carried
    # in the row as code points, 1 = value held in the resident
    # instance store under its stamp), text length, text codes.
    def __init__(self,max_messages):
        self._cap_ws=WaveScalar(float(max_messages)).advance()
        self._motion=[1]
        self._table=ResidentArray([])
        _STORE.register("queue",self)
    def _rows(self):
        flat=self._table.to_list(); rows=[]; i=0
        while i<len(flat):
            prio=int(WaveScalar(flat[i]).classical); stamp=float(WaveScalar(flat[i+1]).classical)
            kind=int(WaveScalar(flat[i+2]).classical); i+=3
            if kind==0:
                msg,i=_decode_name(flat,i)
            else:
                msg=None
            rows.append((prio,stamp,kind,msg))
        # Priority first (highest first), then the field clock's own
        # comparison on the rows' stamps.
        def _order(x,y):
            if x[0]!=y[0]: return -1 if x[0]>y[0] else 1
            return _clock_compare(x[1],y[1])
        rows.sort(key=_cmp_to_key(_order))
        return rows
    def _sync(self,rows):
        flat=[]
        for prio,stamp,kind,msg in rows:
            flat.extend([float(WaveScalar(float(prio)).classical),float(stamp),float(WaveScalar(float(kind)).classical)])
            if kind==0: flat.extend(_encode_name(msg))
        self._table=ResidentArray(flat)
    def send(self,msg,priority=0):
        rows=self._rows()
        cap_i=int(self._cap_ws.classical)
        # Fullness judged from the forms' readings: the free-slot count
        # (the capacity WaveScalar's reading minus the live count read
        # back from the resident table) meets the one-message need by
        # ratio in motion, the crossing handled in _fits.
        if not _fits(self._motion,cap_i-len(rows),1): raise MemoryError("queue full")
        prio_ws=WaveScalar(float(priority)).advance(); prio_i=int(prio_ws.classical)
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        if isinstance(msg,str):
            rows.append((prio_i,stamp,0,msg))
        else:
            _STORE.register(("queue-message",stamp),_QueuedObject(msg))
            rows.append((prio_i,stamp,1,None))
        self._sync(rows)
    def receive(self):
        rows=self._rows()
        if not rows: return None
        prio,stamp,kind,msg=rows[0]
        self._sync(rows[1:])
        if kind==0: return msg
        holder=_store_find(("queue-message",stamp))
        _store_drop(("queue-message",stamp))
        return holder.value if holder is not None else None
    def size(self): return int(WaveScalar(float(len(self._rows()))).classical)
    def capacity(self): return int(self._cap_ws.classical)
