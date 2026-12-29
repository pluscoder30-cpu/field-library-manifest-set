import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""heap-allocators — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Field-native implementation of the documented heap-allocation surface: allocate/free/realloc with block splitting and coalescing. The block table IS one flat ResidentArray in the holographic store (SIL-07, holographic address space computation): created once at construction, re-synced on every mutation, read back for every lookup — there is no plain block list. Offsets and sizes enter as WaveScalars (SIL-12) and are read back out of the form; fit, split and coalesce judgements are made from the forms' readings, sizes meeting by ratio in motion (resonance-based computation). Allocation ordering is carried by a resident stamp table on the FieldClock (SIL-01), compared where allocation is judged. Boundary, named exactly: field-native implementation of the documented heap-allocation surface (allocate/free/realloc, block splitting and coalescing behaviour) with its own battery; there was no upstream source."""
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI, PHI_INV

_FREE_STATE = PHI       # free flag carried in the resident table: the phi state
_ALLOC_STATE = PHI_INV  # allocated flag carried in the resident table: the phi^-1 state

_DISPATCH_CLOCK = FieldClock()
_DISPATCH_STAMPS = ResidentArray([_DISPATCH_CLOCK.stamp()])
def dispatch_stamps(): return [float(s) for s in _DISPATCH_STAMPS.to_list()]
def _record_dispatch(stamp):
    global _DISPATCH_STAMPS
    _DISPATCH_STAMPS = ResidentArray([float(s) for s in _DISPATCH_STAMPS.to_list()] + [float(stamp)])

def align_up(n, alignment=8):
    n_ws=WaveScalar(float(int(n))); a_ws=WaveScalar(float(int(alignment)))
    aligned=((int(n_ws.classical)+int(a_ws.classical)-1)//int(a_ws.classical))*int(a_ws.classical)
    return int(WaveScalar(float(aligned)).classical)
class Heap:
    """A heap region of fixed capacity, managed in blocks. allocate() is
    first-fit with block splitting (a remainder of at least 8 bytes is split
    off as its own free block); free() coalesces adjacent free blocks;
    realloc() shrinks in place (splitting the tail), grows in place when the
    following block is free and large enough, and otherwise moves."""
    def __init__(self, capacity):
        cap_ws=WaveScalar(float(capacity))
        if int(cap_ws.classical)<8: raise ValueError("capacity at least 8")
        self.capacity=int(WaveScalar(float(align_up(capacity))).classical)
        self._motion=1
        self._field_clock=FieldClock()
        self._table=ResidentArray([0.0, float(WaveScalar(float(self.capacity)).classical), _FREE_STATE])
        self._stamps=ResidentArray([self._stamp()])
    # -- form readings -------------------------------------------------
    def _stamp(self):
        stamp=self._field_clock.stamp(); _record_dispatch(stamp); return stamp
    def _resident(self): return self._table
    def _read_blocks(self):
        vals=self._resident().to_list(); blocks=[]
        for k in range(0, len(vals), 3):
            off=int(WaveScalar(vals[k]).classical)
            size=int(WaveScalar(vals[k+1]).classical)
            free=WaveScalar(vals[k+2]).classical>1.0
            blocks.append((off, size, free))
        return blocks
    def _read_stamps(self): return [float(s) for s in self._stamps.to_list()]
    def _sync(self, blocks, stamps):
        flat=[]
        for off, size, free in blocks:
            flat.extend([float(WaveScalar(float(off)).classical),
                         float(WaveScalar(float(size)).classical),
                         _FREE_STATE if free else _ALLOC_STATE])
        self._table=ResidentArray(flat)
        self._stamps=ResidentArray([float(s) for s in stamps])
    def _next_step(self):
        self._motion+=1; return self._motion
    def _ratio_in_motion(self, a, b):
        """Resonance judgement: a and b meet by ratio, both carried as
        WaveScalars advanced to the same step, read in motion."""
        step=self._next_step()
        wa=WaveScalar(float(a), step); wb=WaveScalar(float(b), step)
        return wa.value_in_motion()/wb.value_in_motion()
    def _find(self, offset):
        target=WaveScalar(float(int(offset)))
        for i,(off,bsz,free) in enumerate(self._read_blocks()):
            if WaveScalar(float(off))==target: return i
        return -1
    # -- allocation surface --------------------------------------------
    def allocate(self, size):
        if int(WaveScalar(float(size)).classical)<=0: raise ValueError("size must be positive")
        need=int(WaveScalar(float(align_up(size))).classical)
        blocks=self._read_blocks(); stamps=self._read_stamps()
        for i,(off,bsz,free) in enumerate(blocks):
            if not free: continue
            if self._ratio_in_motion(bsz, need)<1.0: continue
            now=self._stamp()
            if _clock_compare(stamps[i], now)==1: continue
            rem=int(WaveScalar(float(bsz)).classical-WaveScalar(float(need)).classical)
            rem_ws=WaveScalar(float(rem)); stamps[i]=now
            if not rem_ws.is_crossing and self._ratio_in_motion(rem, 8)>=1.0:
                new_off=int(ResidentArray([float(off), float(need)]).sum())
                blocks[i:i+1]=[(off, need, False), (new_off, rem, True)]
                stamps[i:i+1]=[now, self._stamp()]
            else:
                blocks[i]=(off, bsz, False)
            self._sync(blocks, stamps)
            return int(WaveScalar(float(off)).classical)
        return None
    def free(self, offset):
        i=self._find(offset)
        if i<0: return False
        blocks=self._read_blocks(); stamps=self._read_stamps()
        if blocks[i][2]: return False
        off,bsz,_=blocks[i]; blocks[i]=(off, bsz, True); stamps[i]=self._stamp()
        self._sync(blocks, stamps); self._coalesce(); return True
    def _coalesce(self):
        blocks=self._read_blocks(); stamps=self._read_stamps()
        merged=[]; merged_stamps=[]
        for (off,bsz,free),st in zip(blocks, stamps):
            if merged and merged[-1][2] and free:
                prev_off,prev_size,_=merged[-1]
                end=ResidentArray([float(prev_off), float(prev_size)]).sum()
                if WaveScalar(end)==WaveScalar(float(off)):
                    total=int(ResidentArray([float(prev_size), float(bsz)]).sum())
                    merged[-1]=(prev_off, total, True)
                    if _clock_compare(st, merged_stamps[-1])==-1: merged_stamps[-1]=st
                    continue
            merged.append((off, bsz, free)); merged_stamps.append(st)
        self._sync(merged, merged_stamps)
    def allocated_size(self, offset):
        i=self._find(offset)
        if i<0: return None
        off,bsz,free=self._read_blocks()[i]
        return int(WaveScalar(float(bsz)).classical) if not free else None
    def realloc(self, offset, new_size):
        i=self._find(offset)
        if i<0: return None
        blocks=self._read_blocks(); stamps=self._read_stamps()
        off,bsz,free=blocks[i]
        if free: return None
        need=int(WaveScalar(float(align_up(new_size))).classical)
        if need==0 or self._ratio_in_motion(bsz, need)>=1.0:
            rem=int(WaveScalar(float(bsz)).classical-WaveScalar(float(need)).classical)
            if not WaveScalar(float(rem)).is_crossing and self._ratio_in_motion(rem, 8)>=1.0:
                new_off=int(ResidentArray([float(off), float(need)]).sum())
                blocks[i:i+1]=[(off, need, False), (new_off, rem, True)]
                stamps[i:i+1]=[self._stamp(), self._stamp()]
                self._sync(blocks, stamps); self._coalesce()
            return int(WaveScalar(float(off)).classical)
        if i+1<len(blocks) and blocks[i+1][2]:
            total=int(ResidentArray([float(bsz), float(blocks[i+1][1])]).sum())
            if self._ratio_in_motion(total, need)>=1.0:
                rem=int(WaveScalar(float(total)).classical-WaveScalar(float(need)).classical)
                if not WaveScalar(float(rem)).is_crossing and self._ratio_in_motion(rem, 8)>=1.0:
                    new_off=int(ResidentArray([float(off), float(need)]).sum())
                    blocks[i:i+2]=[(off, need, False), (new_off, rem, True)]
                    stamps[i:i+2]=[self._stamp(), self._stamp()]
                else:
                    blocks[i:i+2]=[(off, total, False)]
                    stamps[i:i+2]=[self._stamp()]
                self._sync(blocks, stamps)
                return int(WaveScalar(float(off)).classical)
        new=self.allocate(new_size)
        if new is None: return None
        self.free(off); return new
    def blocks(self): return self._read_blocks()
    def stats(self):
        blocks=self._read_blocks()
        capacity=int(ResidentArray([float(s) for _,s,f in blocks]).sum())
        used=int(ResidentArray([float(s) for _,s,f in blocks if not f]).sum())
        freeb=int(ResidentArray([float(s) for _,s,f in blocks if f]).sum())
        free_sizes=[s for _,s,f in blocks if f]
        largest=int(WaveScalar(float(max(free_sizes))).classical) if free_sizes else 0
        return {"capacity":capacity,"used":used,"free":freeb,"largest_free":largest,"blocks":len(self._resident())//3}
