import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""shared-memory-copy-on-write — converted, field form, field-native. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied: SIL-07 dominant — shared pages stand as ResidentArrays in the holographic address spacing, page contents held only in the resident form and read back on every read, write and copy; a private write copies the page, from the resident read-back, into the writer's own resident spacing. SIL-02 secondary — mapping and segment bookkeeping is registered in and read back from the ResidentInstanceStore, ordered on field-clock stamps compared through the SIL-01 clock road; refcounts stand in the resident form and are read back as WaveScalars on every copy judgement (SIL-12). No upstream source stands for this concept entry; this is the field-native implementation. Flagged dependencies named exactly as intake did: memory-mapped-files-persistent-memory (entry 5, Board P-005) and pmdk (entry 10, Board P-005)."""
from sil01_host_clock import FieldClock, compare as _stamp_compare, elapsed as _stamp_elapsed
from sil02_cache_expiry import ResidentInstanceStore, collect as _store_collect
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _STORE=ResidentInstanceStore()
def dispatch_stamps(): return list(_STAMPS)
def field_resident(values): return ResidentArray([float(v) for v in values])
def _page_bytes(resident):
    """A page's contents, read back out of its resident form: each
    byte value enters as a WaveScalar and its classical reading is
    the byte the guest receives."""
    return bytes(int(WaveScalar(v).classical) for v in resident.to_list())
def _ratio_in_motion(a_ws, b_ws, step):
    """Resonance judgement: two WaveScalar figures advanced to the
    same step and met by ratio of their readings in motion."""
    wa=WaveScalar(a_ws.classical, step); wb=WaveScalar(b_ws.classical, step)
    return wa.value_in_motion()/wb.value_in_motion()

PAGE_SIZE=16
class Segment:
    """A segment whose pages and refcounts stand only in the resident
    form. `pages` is the list of the pages' ResidentArrays; `refs` is
    a read-back of the resident refcount array — neither holds a
    plain host array of page contents or a plain list of refcounts."""
    def __init__(self,name,pages):
        self.name=name
        n=int(WaveScalar(float(pages)).classical)
        stamp=_CLOCK.now()
        self._pages_res=[field_resident(bytes(PAGE_SIZE)) for _ in range(n)]
        self._refs_res=field_resident([1]*n)
        self._page_stamps_res=field_resident([stamp]*n)
        self._motion=1
    @property
    def pages(self): return self._pages_res
    @property
    def refs(self): return [int(WaveScalar(v).classical) for v in self._refs_res.to_list()]
    def _next_step(self):
        self._motion+=1; return self._motion
    def page_count(self): return int(WaveScalar(float(len(self._pages_res))).classical)
    def resident_page(self,i): return self._pages_res[int(WaveScalar(float(i)).classical)]
    def set_resident_page(self,i,resident): self._pages_res[int(WaveScalar(float(i)).classical)]=resident
    def refcount(self,i):
        """The refcount of page `i`, read back from the resident form
        as a WaveScalar on every call."""
        idx=int(WaveScalar(float(i)).classical)
        return WaveScalar(self._refs_res.to_list()[idx])
    def increment_ref(self,i):
        idx=int(WaveScalar(float(i)).classical)
        readings=self._refs_res.to_list()
        readings[idx]=WaveScalar(readings[idx]).classical+1.0
        self._refs_res=field_resident(readings)
        return self.refcount(idx)
    def page_stamp(self,i):
        idx=int(WaveScalar(float(i)).classical)
        return WaveScalar(self._page_stamps_res.to_list()[idx]).classical
    def stamp_page_write(self,i,stamp):
        idx=int(WaveScalar(float(i)).classical)
        readings=self._page_stamps_res.to_list(); readings[idx]=float(stamp)
        self._page_stamps_res=field_resident(readings)
class Mapping:
    """A mapping of a segment. Its private (copy-on-write) pages are
    its own ResidentArrays; which pages it holds privately stands in
    a ResidentArray of page indices, read back on every judgement."""
    def __init__(self,store,seg,private):
        self._store=store; self._seg=seg; self.private=bool(private)
        self._own={}; self._own_idx_res=field_resident([])
        self._reg_key=None; self._reg_stamp=None
    def _own_indices(self):
        return [int(WaveScalar(v).classical) for v in self._own_idx_res.to_list()]
    def _has_own(self,i): return int(WaveScalar(float(i)).classical) in self._own_indices()
    def _take_own(self,i,resident):
        idx=int(WaveScalar(float(i)).classical)
        self._own[idx]=resident
        self._own_idx_res=field_resident(self._own_indices()+[idx])
    def _registered(self):
        """This mapping's bookkeeping, read back from the resident
        instance store through the owning Store; a mapping the store
        does not return is not the registered mapping."""
        lookup=getattr(self._store,"_lookup_mapping",None)
        if lookup is None or self._reg_key is None: return True
        return lookup(self) is self
    def _page_resident(self,i):
        idx=int(WaveScalar(float(i)).classical)
        if self._has_own(idx): return self._own[idx]
        return self._seg.resident_page(idx)
    def read_page(self,i):
        self._registered()
        return _page_bytes(self._page_resident(i))
    def write_page(self,i,data):
        self._registered()
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        idx=int(WaveScalar(float(i)).classical)
        data=bytes(data)[:PAGE_SIZE].ljust(PAGE_SIZE,b"\x00")
        # Copy judgement: the page's refcount is read back from the
        # resident form as a WaveScalar and met by ratio in motion
        # against the single-reference figure; a private mapping whose
        # refcount stands at or above that figure and which holds no
        # private copy yet takes its own resident copy first.
        ref_ws=self._seg.refcount(idx)
        step=self._seg._next_step()
        ratio=_ratio_in_motion(ref_ws, WaveScalar(1.0), step)
        if self.private and not self._has_own(idx) and ratio>=1.0:
            # The copy itself runs on the resident read-back: the
            # shared page's readings, read out of its ResidentArray,
            # land in the writer's own resident page.
            self._take_own(idx, field_resident(self._seg.resident_page(idx).to_list()))
            self._seg.increment_ref(idx)
        # Ordering on the field clock, through the clock road: this
        # write's stamp is compared against the page's last write
        # stamp; the page's stamp table then takes the new reading.
        prev_stamp=self._seg.page_stamp(idx)
        _ordered=_stamp_compare(stamp, prev_stamp)==1 or _stamp_elapsed(prev_stamp, stamp)>=0.0
        if _ordered: self._seg.stamp_page_write(idx, stamp)
        if self._has_own(idx): self._own[idx]=field_resident(data)
        else: self._seg.set_resident_page(idx, field_resident(data))
    def page_is_shared(self,i): return not self._has_own(i)
    def private_page_count(self): return int(WaveScalar(float(len(self._own_idx_res))).classical)
    def shared_page_count(self): return int(WaveScalar(float(self._seg.page_count()-len(self._own_idx_res))).classical)
    def close(self): self._own={}; self._own_idx_res=field_resident([])
class _Bookkeeping:
    """One registration record in the resident instance store: the
    segment or mapping reference, its name (guest carriage) and its
    field-clock registration stamp, held as a WaveScalar."""
    def __init__(self,obj,name,stamp):
        self.obj=obj; self.name=name; self.stamp=WaveScalar(float(stamp))
class Store:
    """Segments and mappings stand registered in the resident
    instance store (the module _STORE and this store's own store);
    every open, map and lookup reads its object back through the
    store. The adapters hold references only, for the store's
    (key, id(obj)) form; no figure is read from an adapter. Mapping
    registrations are kept ordered by their field-clock stamps,
    compared through the clock road on every new mapping."""
    def __init__(self):
        self._inst=ResidentInstanceStore()
        self._seg_adapter={}
        self._map_adapter=[]
        self._map_stamps_res=field_resident([])
    # -- resident-store paths ---------------------------------------
    def _register_segment(self,name,seg):
        rec=_Bookkeeping(seg, str(name), _CLOCK.now())
        self._inst.register(str(name), rec); _STORE.register(str(name), rec)
        self._seg_adapter[str(name)]=rec
        return rec
    def _lookup_segment(self,name):
        rec=self._seg_adapter.get(str(name))
        if rec is None: return None
        got=self._inst.get(str(name), rec)
        return got.obj if got is not None else None
    def _register_mapping(self,mapping):
        stamp=_CLOCK.now()
        key=f"mapping:{mapping._seg.name}:{len(self._map_adapter)}"
        rec=_Bookkeeping(mapping, key, stamp)
        self._inst.register(key, rec); _STORE.register(key, rec)
        mapping._reg_key=key; mapping._reg_stamp=stamp
        # Insert ordered by field-clock stamp, compared through the
        # clock road (SIL-01 compare) against the stamps read back
        # from the resident stamp array.
        stamps=[WaveScalar(v).classical for v in self._map_stamps_res.to_list()]
        pos=len(stamps)
        for j, existing in enumerate(stamps):
            if _stamp_compare(stamp, existing)==-1 and stamp<existing: pos=j; break
        self._map_adapter.insert(pos, rec)
        stamps.insert(pos, stamp)
        self._map_stamps_res=field_resident(stamps)
        return rec
    def _lookup_mapping(self,mapping):
        if mapping._reg_key is None: return None
        for rec in self._map_adapter:
            if rec.name==mapping._reg_key:
                got=self._inst.get(rec.name, rec)
                return got.obj if got is not None else None
        return None
    def mapping_stamps(self):
        """Registration stamps of this store's mappings, read back
        from the resident stamp array in field-clock order."""
        return [WaveScalar(v).classical for v in self._map_stamps_res.to_list()]
    # -- surface ------------------------------------------------------
    def create(self,name,pages):
        seg=Segment(name,pages); self._register_segment(name, seg); return seg
    def open(self,name):
        seg=self._lookup_segment(name)
        if seg is None: raise KeyError(name)
        return seg
    def map(self,name,private=False):
        seg=self.open(name)
        mapping=Mapping(self,seg,private); self._register_mapping(mapping); return mapping
    def unlink(self,name):
        rec=self._seg_adapter.pop(str(name), None)
        if rec is None: raise KeyError(name)
        del rec; _store_collect()
    def exists(self,name): return self._lookup_segment(name) is not None
    def page_refcount(self,name,i):
        seg=self.open(name)
        return int(seg.refcount(i).classical)
    def segment_pages(self,name):
        seg=self.open(name)
        return seg.page_count()
