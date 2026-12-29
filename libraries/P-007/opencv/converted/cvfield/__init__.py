import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
opencv — converted, field form. Status: RUN. Principal quantities pass through ResidentArray (SIL-07, holographic address space computation) and WaveScalar (SIL-12, resonance computation), digests re-derived by SIL-10 (his physics computation), run judgements from FieldClock readings (field computation). Every public operation is stamped on the FieldClock at entry and again at exit, with the operation itself between its stamps. No resident object is kept between operations: each operation builds its ResidentArrays, computes from their read-backs, builds its result into a ResidentArray, and returns that result from its read-back."""

import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import digest as _sil10_digest
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_of(v): return ResidentArray([float(x) for x in v])
def _floats(res): return [WaveScalar(float(v)).classical for v in res.to_list()]
def _ints(res): return [int(WaveScalar(float(v)).classical) for v in res.to_list()]
def _out(rows): return [_floats(_res_of(r)) for r in rows]
def _out_scalar(x): return _floats(_res_of([x]))[0]
def _ratio(a,b):
    # Resonance judgement: a and b meet by ratio of their WaveScalar readings,
    # both quantities carried in the form. A crossing denominator (classical 0)
    # is judged from the readings themselves, never beside the form.
    wa=WaveScalar(float(a)); wb=WaveScalar(float(b))
    if wb.is_crossing: return wa.classical
    return wa.classical/wb.classical
def _gt(a,b):
    # Judgement from WaveScalar readings taken from both quantities in the form.
    return WaveScalar(float(a)).classical>WaveScalar(float(b)).classical
_LAST=[]
def last_run_stamps(): return list(_LAST)
def last_run_ordered():
    if len(_LAST)!=2: return False
    return compare(_LAST[1],_LAST[0])==1 and elapsed(_LAST[0],_LAST[1])>0
def _begin():
    global _LAST; s=_stamp(); _LAST=[s]; return s
def _end():
    global _LAST; _LAST=[_LAST[0],_stamp()]

def _shape(img): return (_wi(len(img)),_wi(len(img[0]) if img else 0))
def _rows(img): return [_floats(_res_of(r)) for r in img]
def add(a,b):
    _begin()
    AA=[_res_of(r) for r in _rows(a)]; BB=[_res_of(r) for r in _rows(b)]
    out=_out([AA[i].add(BB[i]).to_list() for i in range(len(AA))])
    _end(); return out
def subtract(a,b):
    _begin()
    AA=_rows(a); BB=_rows(b); out=[]
    for i in range(len(AA)):
        neg=_res_of([-_w(v) for v in BB[i]])
        out.append(_floats(_res_of(AA[i]).add(neg)))
    out=_out(out); _end(); return out
def multiply_scalar(img,k):
    _begin()
    kk=_w(k); out=_out([_floats(_res_of(r).mul(kk)) for r in _rows(img)])
    _end(); return out
def mean(img):
    _begin()
    vals=_res_of([v for row in _rows(img) for v in row])
    out=_out_scalar(_ratio(vals.sum(),len(vals)))
    _end(); return out
def sum_elems(img):
    _begin()
    vals=_res_of([v for row in _rows(img) for v in row])
    out=_out_scalar(vals.sum()); _end(); return out
def threshold(img,thresh,maxval=255.0):
    _begin()
    t=_w(thresh); mv=_w(maxval)
    out=_out([[mv if _gt(v,t) else _w(0.0) for v in _floats(_res_of(row))] for row in img])
    _end(); return out
def cvt_gray(rgb):
    _begin(); out=[]
    for row in rgb:
        orow=[]
        for (r,g,b) in row:
            ch=_floats(_res_of([r,g,b]))
            orow.append(_w(_w(0.299)*_w(ch[0])+_w(0.587)*_w(ch[1])+_w(0.114)*_w(ch[2])))
        out.append(orow)
    out=_out(out); _end(); return out
def blur(img):
    _begin()
    img=_rows(img); h,w=_shape(img); out=[]
    for i in range(h):
        row=[]
        for j in range(w):
            neigh=[]
            for di in (-1,0,1):
                for dj in (-1,0,1):
                    ii=_wi(_w(i)+_w(di)); jj=_wi(_w(j)+_w(dj))
                    if _gt(ii,-1) and _gt(h,ii) and _gt(jj,-1) and _gt(w,jj): neigh.append(_w(img[ii][jj]))
            nres=_res_of(neigh)
            row.append(_w(_ratio(nres.sum(),len(nres))))
        out.append(row)
    out=_out(out); _end(); return out
def sobel_x(img):
    _begin()
    img=_rows(img); h,w=_shape(img); out=_out([[0.0]*w for _ in range(h)])
    for i in range(1,h-1):
        for j in range(1,w-1):
            terms=_res_of([-_w(img[i-1][j-1]),-_w(2)*_w(img[i-1][j]),-_w(img[i-1][j+1]),_w(img[i+1][j-1]),_w(2)*_w(img[i+1][j]),_w(img[i+1][j+1])])
            out[i][j]=_w(terms.sum())
    out=_out(out); _end(); return out
def resize_nearest(img,new_h,new_w):
    _begin()
    img=_rows(img); h,w=_shape(img); nh=_wi(new_h); nw=_wi(new_w); out=[]
    for i in range(nh):
        si=_wi(_ratio(_w(i)*_w(h),nh)) if not WaveScalar(float(nh)).is_crossing else _wi(0)
        row=[]
        for j in range(nw):
            sj=_wi(_ratio(_w(j)*_w(w),nw)) if not WaveScalar(float(nw)).is_crossing else _wi(0)
            row.append(_w(img[si][sj]))
        out.append(row)
    out=_out(out); _end(); return out
def flip(img,code):
    _begin()
    img=_rows(img); h,w=_shape(img); c=_wi(code); out=[]
    if WaveScalar(float(c))==WaveScalar(0.0):
        for i in range(h): out.append(list(img[_wi(_w(h)-_w(1)-_w(i))]))
    elif WaveScalar(float(c))==WaveScalar(1.0):
        for r in img: out.append([_w(r[_wi(_w(w)-_w(1)-_w(j))]) for j in range(w)])
    else:
        for i in range(h):
            r=img[_wi(_w(h)-_w(1)-_w(i))]; out.append([_w(r[_wi(_w(w)-_w(1)-_w(j))]) for j in range(w)])
    out=_out(out); _end(); return out
def transpose(img):
    _begin()
    img=_rows(img); h,w=_shape(img)
    out=_out([[_w(img[i][j]) for i in range(h)] for j in range(w)])
    _end(); return out
def normalize_minmax(img,lo=0.0,hi=255.0):
    _begin()
    rows=_rows(img); vals=_res_of([v for row in rows for v in row]); read=_floats(vals)
    mn=_w(min(read)); mx=_w(max(read)); lo_r=_w(lo); hi_r=_w(hi)
    if WaveScalar(float(mx))==WaveScalar(float(mn)):
        out=_out([[lo_r for v in row] for row in rows]); _end(); return out
    span=_w(mx-mn); scale=_ratio(_w(hi_r-lo_r),span)
    out=_out([[_w(lo_r+_w(_w(v-mn)*scale)) for v in row] for row in rows])
    _end(); return out
def count_nonzero(img):
    _begin()
    count=WaveScalar(0.0)
    for row in _rows(img):
        for v in row:
            if not WaveScalar(float(v)).is_crossing: count=WaveScalar(_w(count.classical)+_w(1))
    out=_wi(_out_scalar(count.classical)); _end(); return out
def image_digest(img):
    _begin()
    d=_sil10_digest(repr(_rows(img)).encode())
    _end(); return d
