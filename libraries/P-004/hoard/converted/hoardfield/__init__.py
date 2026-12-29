import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""hoard allocation surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/hoard): SIL-07 value arrays (14 sample hits) — the superblock table, the block table and the allocation table are ResidentArrays in the holographic store (holographic address space computation), re-synced on every mutation and read back for every lookup and for stats, with no plain dict or list of allocations or superblocks beside them; SIL-04 thread/lock form (186) — heap and superblock ordering is carried by field stamps on the field clock: each allocation row carries its field-clock stamp and the allocation table is read back in stamp order by the field clock's comparison; SIL-12 scalar values (134) — sizes and offsets pass through WaveScalars (resonance-based computation: a request size meets a block or superblock capacity by ratio of waveform readings in motion, and the returned offset is read out of the form); SIL-02 (63) — allocations held in the resident instance store form. No lock-free claim is made for the field form. Boundary, named exactly: the Hoard allocation surface in field form; the native allocator machinery (per-processor heaps' platform layer) beneath the surface is the boundary."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)

# Resident table row widths. The superblock table row is:
# sid, owner, superblock size. The block table row is:
# sid, offset, block size, free flag (1 = free, 2 = in use).
# The allocation table row is: handle, sid, offset, need, field-clock stamp.
_SB_ROW=3
_BLK_ROW=4
_ALLOC_ROW=5
_FREE=1.0
_USED=2.0
def _fits(capacity, need):
    """Resonance-based fit judgement: a capacity meets a need by ratio
    in motion — both enter as WaveScalars, both are advanced (the
    waveform in motion, phi / phi^-1), and the capacity fits when its
    reading stands at ratio >= 1 to the need's reading."""
    cap=WaveScalar(float(capacity)).advance()
    req=WaveScalar(float(need)).advance()
    return cap.classical/req.classical>=1.0
def _align_w(w):
    """The aligned need, read out of a WaveScalar of the aligned size:
    the request's reading is taken from the form, aligned to 8, and the
    aligned size re-enters the form before it is read back."""
    n=int(w.classical)
    return WaveScalar(float(((n+7)//8)*8))
class Hoard:
    """The Hoard allocator surface: per-processor heaps drawing on
    superblocks of a fixed size, plus one global heap. When a superblock
    becomes completely empty it moves to the global heap; a heap that needs
    a superblock takes one from the global heap before making a new one.

    The superblock table, the block table and the allocation table are
    the ResidentArrays `self._sb_table`, `self._blk_table` and
    `self._alloc_table` and nothing else: there is no plain dict of
    superblocks or allocations beside them. Every lookup and every
    stats figure is read back from the resident forms (to_list() at the
    boundary); every mutation rebuilds and re-syncs the ResidentArray
    from the rows read out of it.
    """
    def __init__(self, num_processors=2, superblock_size=128):
        pw=WaveScalar(float(num_processors)); sw=WaveScalar(float(superblock_size))
        if int(pw.classical)<1: raise ValueError("at least one processor heap")
        if int(sw.classical)<16: raise ValueError("superblock at least 16")
        self._proc_w=pw; self._sbsize_w=sw
        self.num_processors=int(pw.classical); self.superblock_size=int(sw.classical)
        self._sb_table=ResidentArray([]); self._blk_table=ResidentArray([]); self._alloc_table=ResidentArray([])
        self._next_sb=0; self._next_handle=1
    # --- resident table read-back and re-sync (holographic address space) ---
    def _sb_rows(self):
        flat=self._sb_table.to_list()
        return [tuple(flat[i:i+_SB_ROW]) for i in range(0,len(flat),_SB_ROW)]
    def _blk_rows(self):
        flat=self._blk_table.to_list()
        return [tuple(flat[i:i+_BLK_ROW]) for i in range(0,len(flat),_BLK_ROW)]
    def _alloc_rows(self):
        flat=self._alloc_table.to_list()
        rows=[tuple(flat[i:i+_ALLOC_ROW]) for i in range(0,len(flat),_ALLOC_ROW)]
        # Allocation ordering is carried by the field-clock stamps in
        # the rows themselves, compared on the field clock's comparison.
        rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[4],y[4])))
        return rows
    def _sync_sbs(self, rows): self._sb_table=ResidentArray([float(v) for row in rows for v in row])
    def _sync_blks(self, rows): self._blk_table=ResidentArray([float(v) for row in rows for v in row])
    def _sync_allocs(self, rows): self._alloc_table=ResidentArray([float(v) for row in rows for v in row])
    def _blocks_of(self, sid):
        return [(off,bsz,flag) for (s,off,bsz,flag) in self._blk_rows() if int(s)==int(sid)]
    def _set_blocks(self, sid, blocks):
        out=[]; placed=False
        for (s,off,bsz,flag) in self._blk_rows():
            if int(s)==int(sid):
                if not placed:
                    out.extend((float(sid),float(o),float(b),float(f)) for (o,b,f) in blocks); placed=True
            else: out.append((s,off,bsz,flag))
        if not placed: out.extend((float(sid),float(o),float(b),float(f)) for (o,b,f) in blocks)
        self._sync_blks(out)
    def _owner_of(self, sid):
        for row in self._sb_rows():
            if int(row[0])==int(sid): return int(WaveScalar(row[1]).classical)
        return None
    def _set_owner(self, sid, owner):
        ow=int(WaveScalar(float(owner)).classical)
        self._sync_sbs([(r[0],float(ow),r[2]) if int(r[0])==int(sid) else r for r in self._sb_rows()])
    def _check(self, proc):
        p=int(WaveScalar(float(proc)).classical)
        if not 0<=p<self.num_processors: raise ValueError("processor out of range")
        return p
    def _new_sb(self, owner):
        sid=int(WaveScalar(float(self._next_sb)).classical); self._next_sb+=1
        ow=int(WaveScalar(float(owner)).classical)
        size=int(self._sbsize_w.classical)
        rows=self._sb_rows(); rows.append((float(sid),float(ow),float(size))); self._sync_sbs(rows)
        self._set_blocks(sid, [(int(WaveScalar(0.0).classical), size, _FREE)])
        return sid
    def _claim(self, proc):
        for row in self._sb_rows():
            if int(row[1])==-1: self._set_owner(row[0], proc); return int(WaveScalar(row[0]).classical)
        return self._new_sb(proc)
    def _allocate_in(self, sid, need):
        """First fit inside one superblock, judged from the resident
        block table: the fit is the resonance ratio judgement `_fits`
        on the block size and the need, both WaveScalar readings; the
        split remainder is read out of a WaveScalar; the returned
        offset is read out of a WaveScalar of the chosen block's
        offset, itself read back from the ResidentArray."""
        blocks=self._blocks_of(sid)
        for i,(off,bsz,flag) in enumerate(blocks):
            if flag==_FREE and _fits(bsz, need):
                rem=int(WaveScalar(float(int(bsz)-int(need))).classical)
                if _fits(rem, 8) and rem!=0:
                    blocks[i:i+1]=[(off,need,_USED),(int(WaveScalar(float(int(off)+int(need))).classical),rem,_FREE)]
                else: blocks[i]=(off,bsz,_USED)
                self._set_blocks(sid, blocks)
                return int(WaveScalar(float(off)).classical)
        return None
    def _free_block(self, sid, offset):
        target=int(WaveScalar(float(offset)).classical)
        blocks=self._blocks_of(sid)
        for i,(off,bsz,flag) in enumerate(blocks):
            if int(off)==target and flag==_USED:
                blocks[i]=(off,bsz,_FREE)
                out=[]
                for b in blocks:
                    if out and out[-1][2]==_FREE and b[2]==_FREE and out[-1][0]+out[-1][1]==b[0]: out[-1]=(out[-1][0],out[-1][1]+b[1],_FREE)
                    else: out.append(b)
                self._set_blocks(sid, out); return True
        return False
    def _is_empty(self, sid):
        blocks=self._blocks_of(sid); return len(blocks)==1 and blocks[0][2]==_FREE
    def _find(self, handle):
        h=float(int(WaveScalar(float(handle)).classical))
        for row in self._alloc_rows():
            if row[0]==h: return row
        return None
    def malloc(self, proc, size):
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        p=self._check(proc)
        w=WaveScalar(float(size)).advance()
        if int(w.classical)<=0: raise ValueError("size must be positive")
        need=int(_align_w(w).classical)
        if not _fits(int(self._sbsize_w.classical), need): return None
        for row in self._sb_rows():
            if int(row[1])==p:
                off=self._allocate_in(row[0], need)
                if off is not None: return self._reg(row[0],off,need,stamp)
        sid=self._claim(p); off=self._allocate_in(sid,need); return self._reg(sid,off,need,stamp)
    def _reg(self, sid, off, need, stamp):
        h=int(WaveScalar(float(self._next_handle)).classical); self._next_handle+=1
        rows=self._alloc_rows()
        rows.append((float(h),float(int(WaveScalar(float(sid)).classical)),float(int(WaveScalar(float(off)).classical)),float(int(WaveScalar(float(need)).classical)),float(stamp)))
        self._sync_allocs(rows); return h
    def calloc(self, proc, count, size):
        total=int(WaveScalar(float(count)).classical)*int(WaveScalar(float(size)).classical)
        return self.malloc(proc, total)
    def free(self, handle):
        rec=self._find(handle)
        if rec is None: return False
        self._sync_allocs([row for row in self._alloc_rows() if row[0]!=rec[0]])
        sid=int(rec[1]); off=int(WaveScalar(rec[2]).classical)
        self._free_block(sid, off)
        if self._is_empty(sid): self._set_owner(sid, -1)
        return True
    def realloc(self, handle, size):
        rec=self._find(handle)
        if rec is None: return None
        sid=int(rec[1]); owner=self._owner_of(sid); proc=owner if owner is not None and owner>=0 else 0
        new=self.malloc(proc, size)
        if new is None: return None
        self.free(handle); return new
    def allocation_size(self, handle):
        rec=self._find(handle); return int(WaveScalar(rec[3]).classical) if rec else None
    def allocation_superblock(self, handle):
        rec=self._find(handle); return int(WaveScalar(rec[1]).classical) if rec else None
    def global_superblocks(self):
        return sorted(int(WaveScalar(r[0]).classical) for r in self._sb_rows() if int(r[1])==-1)
    def heap_superblocks(self, proc):
        p=self._check(proc)
        return sorted(int(WaveScalar(r[0]).classical) for r in self._sb_rows() if int(r[1])==p)
    def stats(self):
        sb_rows=self._sb_rows(); blk_rows=self._blk_rows(); alloc_rows=self._alloc_rows()
        used=int(ResidentArray([bsz for (_s,_o,bsz,flag) in blk_rows if flag==_USED]).sum())
        return {"processors":int(self._proc_w.classical),"superblock_size":int(self._sbsize_w.classical),
                "superblocks":int(WaveScalar(float(len(sb_rows))).classical),
                "global_superblocks":int(WaveScalar(float(len([r for r in sb_rows if int(r[1])==-1]))).classical),
                "live_allocations":int(WaveScalar(float(len(alloc_rows))).classical),
                "used_bytes":used}
VERSION="3.13"
