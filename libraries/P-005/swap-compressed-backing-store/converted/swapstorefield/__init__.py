import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
swap-compressed-backing-store — converted, field form, field-native. Status: RUN. Roads applied: SIL-07 dominant — compressed pages stand as field residents in the holographic address spacing: the pool table, the compressed token streams and the digest bytes are ResidentArrays, read back on every operation; SIL-02 secondary — pool ordering and eviction are judged on FieldClock readings carried in the resident rows and compared through the clock road's compare; SIL-10 — the integrity digest is the SIL-10 serialization/hash road's digest, its bytes resident in the pool, re-derived on fetch and judged against the resident reading, never trusted stored; SIL-12 — page bytes, token values, sizes and offsets are read through WaveScalar readings. The compression itself runs in the field form: a page enters the holographic store as a ResidentArray, and the compressed token stream is produced by field computation on the resident read-backs — run-length blocks where consecutive WaveScalar readings match, literal blocks where they do not — and stands resident as the page's compressed form, from which fetch restores the page byte-for-byte. No host compression library stands anywhere in this tree. No upstream source stands for this concept entry; this is the field-native implementation. Its concrete homes are kernel trees (zswap/zram inside the Linux kernel) and no kernel entry stands on Board P-005 — named exactly as intake named it."""
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil02_cache_expiry import ResidentInstanceStore
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import digest, rederive_digest
from sil12_scalar_values import WaveScalar
_STORE=ResidentInstanceStore()

# One page in the resident pool table, five resident values wide:
# handle, field-clock stamp of the page's last access (store or fetch),
# compressed length (token count), original length, token offset into
# the resident token stream table. The page's compressed token stream
# stands in the token table at that offset for that many values; the
# page's digest bytes stand in the digest table, 32 values wide,
# parallel to the pool rows.
_ROW=5
_DIGW=32

def _field_compress(data):
    """Compress one page in the field form and return its token stream.

    The page bytes enter the holographic store as a ResidentArray and
    are read back through WaveScalar readings; the compression is
    computed on those resident readings alone. A run block (header
    127+count, then the byte once) is emitted where consecutive
    WaveScalar readings match — the resonance judgement, equality of
    waveform readings — and a literal block (header count-1, then the
    bytes) where they do not. The token stream is the compressed form:
    decompression restores the page byte-for-byte from it alone.
    """
    page=ResidentArray([float(b) for b in data])
    vals=[int(WaveScalar(v).classical) for v in page.to_list()]
    n=len(vals); tokens=[]; i=0
    def run_at(j):
        r=1
        while j+r<n and r<128 and WaveScalar(float(vals[j+r]))==WaveScalar(float(vals[j])): r+=1
        return r
    while i<n:
        run=run_at(i)
        if run>=3:
            tokens.append(127+run); tokens.append(vals[i]); i+=run
        else:
            start=i; i+=run
            while i<n and i-start<128:
                r=run_at(i)
                if r>=3: break
                i+=min(r,128-(i-start))
            lit=vals[start:i]
            tokens.append(len(lit)-1); tokens.extend(lit)
    return tokens

def _field_decompress(tokens):
    """Restore a page byte-for-byte from its resident token stream alone.

    Every token is read through a WaveScalar reading; a header at or
    above 128 expands its single following byte by the run count the
    header carries, a header below 128 copies the literal bytes that
    follow it.
    """
    vals=[int(WaveScalar(float(t)).classical) for t in tokens]
    out=bytearray(); i=0
    while i<len(vals):
        h=vals[i]; i+=1
        if h>=128:
            count=h-127; v=vals[i]; i+=1; out.extend([v]*count)
        else:
            count=h+1; out.extend(vals[i:i+count]); i+=count
    return bytes(out)

class SwapStore:
    def __init__(self, capacity):
        if int(capacity)<1: raise ValueError("capacity starts at 1")
        self.capacity=int(capacity); self._hits=0; self._misses=0; self._evictions=0
        self._clock=FieldClock(); self._stamps=[]; self._now_stamp=None
        self._pool=ResidentArray([])
        self._tokens=ResidentArray([])
        self._digests=ResidentArray([])
        self._next_handle=1
        # Guest carriage, indexed by the handle the resident form
        # produces: page keys (any hashable) cannot land in the numeric
        # resident form; they are carried by handle and read at the
        # boundary. No judgement is made from this carriage — existence,
        # order, size and eviction are all read from the resident pool
        # table and the field clock.
        self._key_handle={}
        _STORE.register("swapstore", self)
    # -- field clock ---------------------------------------------------
    def _advance(self):
        stamp=self._clock.stamp(); self._stamps.append(stamp); self._now_stamp=stamp
        return stamp
    # -- resident pool ---------------------------------------------------
    def _read_rows(self):
        flat=self._pool.to_list()
        return [tuple(flat[i:i+_ROW]) for i in range(0,len(flat),_ROW)]
    def _read_streams(self, rows):
        flat=self._tokens.to_list()
        return [flat[int(r[4]):int(r[4])+int(r[2])] for r in rows]
    def _read_digests(self, rows):
        flat=self._digests.to_list()
        return [bytes(int(v) for v in flat[i*_DIGW:(i+1)*_DIGW]) for i in range(len(rows))]
    def _sync(self, rows, streams, digests):
        pool=[]; toks=[]; digs=[]
        for row,stream,dig in zip(rows,streams,digests):
            pool.extend([row[0],row[1],float(len(stream)),row[3],float(len(toks))])
            toks.extend(float(t) for t in stream)
            digs.extend(float(b) for b in dig)
        self._pool=ResidentArray(pool)
        self._tokens=ResidentArray(toks)
        self._digests=ResidentArray(digs)
    def _find(self, rows, page):
        handle=self._key_handle.get(page)
        if handle is None: return None
        for idx,row in enumerate(rows):
            if row[0]==float(handle): return idx
        return None
    def _drop(self, rows, streams, digests, idx):
        handle=int(rows[idx][0])
        for key,h in list(self._key_handle.items()):
            if h==handle: del self._key_handle[key]
        del rows[idx]; del streams[idx]; del digests[idx]
    def _earliest(self, rows):
        # Eviction judgement: the victim is the page whose resident
        # field-clock stamp is earliest, stamps compared through the
        # clock road's own compare — never host order, never a counter.
        victim=0
        for idx in range(1,len(rows)):
            if rows[idx][1]!=rows[victim][1] and _clock_compare(rows[idx][1],rows[victim][1])==-1:
                victim=idx
        return victim
    def _sizes(self): return ResidentArray([r[2] for r in self._read_rows()])
    # -- surface ---------------------------------------------------------
    def store(self, page, data):
        self._advance(); data=bytes(data)
        tokens=_field_compress(data); dig=bytes.fromhex(digest(data))
        rows=self._read_rows(); streams=self._read_streams(rows); digests=self._read_digests(rows)
        old=self._find(rows,page)
        if old is not None: self._drop(rows,streams,digests,old)
        handle=self._next_handle; self._next_handle+=1
        rows.append((float(handle),float(self._now_stamp),float(len(tokens)),float(len(data)),0.0))
        streams.append([float(t) for t in tokens]); digests.append(dig)
        self._key_handle[page]=handle
        while len(rows)>self.capacity:
            self._drop(rows,streams,digests,self._earliest(rows)); self._evictions+=1
        self._sync(rows,streams,digests)
        idx=self._find(self._read_rows(),page)
        return int(WaveScalar(self._read_rows()[idx][2]).classical)
    swap_out=store
    def fetch(self, page, default=None):
        self._advance()
        rows=self._read_rows()
        idx=self._find(rows,page)
        if idx is None: self._misses+=1; return default
        self._hits+=1
        streams=self._read_streams(rows); digests=self._read_digests(rows)
        data=_field_decompress(streams[idx])
        if rederive_digest(data)!=digests[idx].hex(): raise ValueError("integrity digest mismatch")
        row=rows[idx]
        rows[idx]=(row[0],float(self._now_stamp),row[2],row[3],row[4])
        self._sync(rows,streams,digests)
        return data
    swap_in=fetch
    def contains(self, page): return self._find(self._read_rows(),page) is not None
    def remove(self, page):
        rows=self._read_rows()
        idx=self._find(rows,page)
        if idx is None: return False
        streams=self._read_streams(rows); digests=self._read_digests(rows)
        self._drop(rows,streams,digests,idx); self._sync(rows,streams,digests)
        return True
    def clear(self):
        self._sync([],[],[]); self._key_handle.clear()
    def size(self): return len(self._pool)//_ROW
    def pages_lru(self):
        from functools import cmp_to_key
        rows=sorted(self._read_rows(),key=cmp_to_key(lambda a,b: _clock_compare(a[1],b[1])))
        by_handle={h:key for key,h in self._key_handle.items()}
        return [by_handle[int(r[0])] for r in rows]
    def resident_sizes(self): return self._sizes().to_list()
    def field_stamps(self): return list(self._stamps)
    def stats(self):
        rows=self._read_rows()
        cb=int(self._sizes().sum()); ob=int(ResidentArray([r[3] for r in rows]).sum())
        return {"stored":len(rows),"hits":self._hits,"misses":self._misses,"evictions":self._evictions,"compressed_bytes":cb,"original_bytes":ob,"compression_ratio":round(ob/cb,4) if cb else 0.0}
