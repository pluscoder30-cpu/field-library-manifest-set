import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""glibc core documented surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
Roads: SIL-10 file bytes with re-derived digests; SIL-12 libm values carried as WaveScalars and computed in the waveform form; SIL-09 stdio endpoints as guest contracts; SIL-05 allocation identities off the phi walk and the rand stream stepped in the resident form; SIL-07 buffers and computation rows are ResidentArrays in the holographic store; SIL-11 locale and calendar names stand as guest data, judgements stamped on the field clock; SIL-01 time computed from civil quantities in the field forms and judged on the field clock.
Boundary: the C library service surface in field form over the resident store. The host actual libc still loads the interpreter; that is the test side, never claimed as converted.
"""
from sil01_host_clock import FieldClock, compare as _clock_compare, elapsed as _clock_elapsed
from sil05_rng_seed import PhiWalkRNG
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil10_serialization_hash import digest, rederive_digest
from sil11_calendar_locale import GuestCalendar, judge
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_GUEST = split_dependencies(["glibc-stdio"], endpoints=[GuestContract("host-libc-loader","guest contract")])
_FILES = {}
_DIGESTS = {}
class File:
    def __init__(self, name, mode):
        self.name=name; self.mode=mode; self.pos=0; self.closed=False; self.stamp=_CLOCK.now()
        if "w" in mode: _FILES[name]=ResidentArray([])
        elif name not in _FILES: raise FileNotFoundError(name)
    def _bytes(self): return bytes(int(v)&0xFF for v in _FILES[self.name].to_list())
    def _set(self, data): _FILES[self.name]=ResidentArray([float(b) for b in data])
    def _check_digest(self):
        fresh=_CLOCK.stamp()
        if _clock_compare(fresh, self.stamp)!=1: raise OSError("glibc-file field-clock stamp judgement: order")
        if _clock_elapsed(self.stamp, fresh)<=0.0: raise OSError("glibc-file field-clock stamp judgement: elapsed")
        stored=_DIGESTS.get(self.name)
        if stored is not None and rederive_digest(self._bytes())!=stored: raise OSError("glibc-file digest mismatch on read")
    def write(self, data):
        if isinstance(data,str): data=data.encode()
        buf=bytearray(self._bytes())
        if self.pos>len(buf): buf.extend(b"\x00"*(self.pos-len(buf)))
        end=self.pos+len(data)
        if end>len(buf): buf.extend(b"\x00"*(end-len(buf)))
        buf[self.pos:end]=data; self.pos=end; self._set(bytes(buf)); self.digest=digest(bytes(buf)); _DIGESTS[self.name]=self.digest; return len(data)
    def read(self, n=-1):
        self._check_digest(); buf=self._bytes(); out=buf[self.pos:] if n<0 else buf[self.pos:self.pos+n]; self.pos+=len(out); return out
    def gets(self, n=-1):
        self._check_digest(); buf=self._bytes(); end=buf.find(b"\n", self.pos); end=len(buf) if end<0 else end+1
        if n>=0: end=min(end, self.pos+n-1) if n>0 else self.pos
        out=buf[self.pos:end]; self.pos=end; return out.decode()
    def seek(self, off, whence=0):
        self.pos = off if whence==0 else (self.pos+off if whence==1 else len(self._bytes())+off); return 0
    def tell(self): return self.pos
    def close(self): self.closed=True; return 0
def fopen(name, mode="r"): return File(name, mode)
def fread(f, n): return f.read(n)
def fwrite(f, data): return f.write(data)
def fgets(f, n=-1): return f.gets(n)
def fclose(f): return f.close()
def strlen(s): return int(WaveScalar(len(s)).classical)
def memcpy(dst, src, n=None): return bytes(src)[:n] if n is not None else bytes(src)
def memset(val, n): return bytes([val & 0xFF])*n
def memcmp(a,b): return (bytes(a)>bytes(b))-(bytes(a)<bytes(b))
def strcmp(a,b): return (a>b)-(a<b)
def strcat(a,b): return a+b
def strchr(s,c):
    i=s.find(c); return s[i:] if i>=0 else None
class Block:
    def __init__(self, size, identity):
        self.size=size; self.identity=identity; self._arr=ResidentArray([0.0]*size); self.freed=False
    @property
    def data(self): return bytearray(int(v)&0xFF for v in self._arr.to_list())
    def write(self, data, off=0):
        vals=[float(b) for b in self.data]; vals[off:off+len(data)]=[float(b) for b in data]; self._arr=ResidentArray(vals); return len(data)
    def read(self, n=None, off=0): return bytes(self.data[off:] if n is None else self.data[off:off+n])
_rng = PhiWalkRNG("glibc-malloc")
def malloc(size): return Block(size, _rng.random())
def calloc(n, size): return malloc(int(WaveScalar(_fmul(float(n), float(size))).classical))
def free(b): b.freed=True
def realloc(b, size):
    nb=malloc(size); old=b.read(); nb.write(old[:size]); free(b); return nb
# --- field computation helpers (SIL-12 resonance / SIL-07 holographic) ---
_motion=[1]
def _next_step():
    _motion[0]+=1; return _motion[0]
def _in_motion(x):
    return WaveScalar(float(x), _next_step())
def _ratio_in_motion(a, b):
    step=_next_step(); wa=WaveScalar(float(a), step); wb=WaveScalar(float(b), step)
    return wa.value_in_motion()/wb.value_in_motion()
def _fadd(a, b): return ResidentArray([float(a)]).add(float(b)).to_list()[0]
def _fmul(a, b): return ResidentArray([float(a)]).mul(float(b)).to_list()[0]
def _fsum(terms): return ResidentArray([float(t) for t in terms]).sum()
def _read_scalar(x): return WaveScalar(float(x)).classical
def _fdiv(a, b):
    # Division itself runs in the waveform form: both quantities enter as
    # WaveScalars at the same motion step and the quotient is their ratio
    # in motion, read back through WaveScalar. A crossing numerator is the
    # crossing reading itself.
    av=_read_scalar(a); bv=_read_scalar(b)
    if av==0.0: return _read_scalar(0.0)
    return _read_scalar(_ratio_in_motion(av, bv))
def _ifloordiv(a, b):
    # Integer floor division carried in the field forms: the quotient is
    # the floor of the waveform ratio, then corrected by ResidentArray
    # products/sums until the remainder stands in [0, b). Positive
    # divisors only - every divisor in this surface is a positive
    # constant of the day-count, the series, or the LCG modulus.
    av=int(WaveScalar(float(a)).classical); bv=int(WaveScalar(float(b)).classical)
    if bv<=0: raise ValueError("field integer division: divisor must be positive")
    if av==0: return int(WaveScalar(0.0).classical)
    q=f_floor(_fdiv(float(av), float(bv)))
    for _ in range(8):
        diff=_fadd(float(av), -_fmul(float(q), float(bv)))
        if diff>=float(bv): q=int(WaveScalar(_fadd(float(q), 1.0)).classical)
        elif diff<0.0: q=int(WaveScalar(_fadd(float(q), -1.0)).classical)
        else: break
    return q
def _imod(a, b):
    # Modulo carried in the field forms: a - floor_div(a, b) * b, the
    # product a ResidentArray multiplication and the difference a
    # ResidentArray addition read back through WaveScalar.
    av=int(WaveScalar(float(a)).classical); bv=int(WaveScalar(float(b)).classical)
    q=_ifloordiv(av, bv)
    return int(WaveScalar(_fadd(float(av), -_fmul(float(q), float(bv)))).classical)
_PI=_read_scalar(3.141592653589793)
def f_fabs(x):
    v=_in_motion(x).classical; return _read_scalar(-v if _ratio_in_motion(v, 1.0) < 0.0 else v)
def f_floor(x):
    v=_in_motion(x).classical; i=int(v); out=i if (v>=0.0 or v==float(i)) else int(WaveScalar(_fadd(float(i), -1.0)).classical); return int(_read_scalar(out))
def f_ceil(x):
    v=_in_motion(x).classical; i=int(v); out=i if (v<=0.0 or v==float(i)) else int(WaveScalar(_fadd(float(i), 1.0)).classical); return int(_read_scalar(out))
def f_sqrt(x):
    v=_in_motion(x).classical
    if v<0.0: raise ValueError("sqrt of negative")
    if v==0.0: return _read_scalar(0.0)
    y=v if v>=1.0 else 1.0
    for _ in range(80):
        y=_fmul(_fadd(y, _fdiv(v, y)), 0.5); y=_read_scalar(y)
    return y
def _exp_series(r):
    terms=[1.0]; term=1.0
    for n in range(1, 45):
        term=_read_scalar(_fdiv(_fmul(term, r), float(n))); terms.append(term)
    return _fsum(terms)
def f_exp(x):
    v=_in_motion(x).classical
    if v==0.0: return _read_scalar(1.0)
    k=0; r=v
    while r>0.5 or r<-0.5: r=_read_scalar(_fdiv(r, 2.0)); k+=1
    s=_exp_series(r)
    for _ in range(k): s=_read_scalar(_fmul(s, s))
    return s
def _ln2():
    z=_read_scalar(_fdiv(1.0, 3.0)); terms=[]; power=z
    for n in range(60):
        terms.append(_read_scalar(_fdiv(power, _fadd(_fmul(2.0, float(n)), 1.0)))); power=_read_scalar(_fmul(power, _fmul(z, z)))
    return _fmul(_fsum(terms), 2.0)
def f_log(x):
    v=_in_motion(x).classical
    if v<=0.0: raise ValueError("log of non-positive")
    k=0; m=v
    while m>=2.0: m=_read_scalar(_fdiv(m, 2.0)); k+=1
    while m<1.0: m=_read_scalar(_fmul(m, 2.0)); k-=1
    z=_read_scalar(_fdiv(_fadd(m, -1.0), _fadd(m, 1.0))); terms=[]; power=z
    for n in range(80):
        terms.append(_read_scalar(_fdiv(power, _fadd(_fmul(2.0, float(n)), 1.0)))); power=_read_scalar(_fmul(power, _fmul(z, z)))
    return _read_scalar(_fsum([_fmul(_fsum(terms), 2.0), _fmul(float(k), _ln2())]))
def _reduce_angle(v):
    two_pi=_fmul(_PI, 2.0); n=f_floor(_fdiv(v, two_pi)); r=_read_scalar(_fadd(v, -_fmul(float(n), two_pi)))
    if r>_PI: r=_read_scalar(_fadd(r, -two_pi))
    if r<-_PI: r=_read_scalar(_fadd(r, two_pi))
    return r
def f_sin(x):
    r=_reduce_angle(_in_motion(x).classical); terms=[r]; term=r; r2=_fmul(r, r)
    for n in range(1, 30):
        term=_read_scalar(_fdiv(-_fmul(term, r2), _fmul(float(2*n), float(2*n+1)))); terms.append(term)
    return _read_scalar(_fsum(terms))
def f_cos(x):
    r=_reduce_angle(_in_motion(x).classical); terms=[1.0]; term=1.0; r2=_fmul(r, r)
    for n in range(1, 30):
        term=_read_scalar(_fdiv(-_fmul(term, r2), _fmul(float(2*n-1), float(2*n)))); terms.append(term)
    return _read_scalar(_fsum(terms))
def f_pow(x, y):
    xv=_in_motion(x).classical; yv=_in_motion(y).classical
    if yv==float(int(yv)) and abs(yv)<1000.0:
        n=int(yv); out=1.0
        for _ in range(abs(n)): out=_read_scalar(_fmul(out, xv))
        return _read_scalar(out) if n>=0 else _read_scalar(_fdiv(1.0, out))
    return f_exp(_fmul(yv, f_log(xv)))
# --- time: civil quantities in the field forms, judged on the field clock (SIL-01 / SIL-11) ---
EPOCH_BASE=1704067200
_TIME_STAMPS=ResidentArray([])
_TIME_EPOCHS=ResidentArray([])
def _record_time(epoch):
    stamp=_CLOCK.stamp(); stamps=_TIME_STAMPS.to_list(); epochs=_TIME_EPOCHS.to_list()
    stamps.append(float(stamp)); epochs.append(float(epoch))
    globals()["_TIME_STAMPS"]=ResidentArray(stamps); globals()["_TIME_EPOCHS"]=ResidentArray(epochs); return stamp
def _int_reading(v): return int(WaveScalar(float(v)).classical)
def _days_from_civil(y, m, d):
    y=_int_reading(y); m=_int_reading(m); d=_int_reading(d)
    ya=_int_reading(_fadd(float(y), -1.0 if m<=2 else 0.0)); era=_ifloordiv(ya if ya>=0 else _int_reading(_fadd(float(ya), -399.0)), 400); yoe=_int_reading(_fsum([ya, -_fmul(era, 400.0)]))
    mp=_imod(_int_reading(_fadd(float(m), 9.0)), 12); doy=_int_reading(_fsum([float(_ifloordiv(_int_reading(_fadd(_fmul(153.0, float(mp)), 2.0)), 5)), _fadd(float(d), -1.0)]))
    doe=_int_reading(_fsum([_fmul(float(yoe), 365.0), float(_int_reading(_fadd(float(_ifloordiv(yoe, 4)), -float(_ifloordiv(yoe, 100))))), float(doy)]))
    return _int_reading(_fsum([_fmul(float(era), 146097.0), float(doe), -719468.0]))
def _civil_from_days(z):
    z=_int_reading(_fsum([float(z), 719468.0])); era=_ifloordiv(z if z>=0 else _int_reading(_fadd(float(z), -146096.0)), 146097)
    doe=_int_reading(_fsum([float(z), -_fmul(float(era), 146097.0)]))
    yoe=_ifloordiv(_int_reading(_fsum([float(doe), -float(_ifloordiv(doe, 1460)), float(_ifloordiv(doe, 36524)), -float(_ifloordiv(doe, 146096))])), 365); y=_int_reading(_fsum([float(yoe), _fmul(float(era), 400.0)]))
    doy=_int_reading(_fsum([float(doe), -_fsum([_fmul(float(yoe), 365.0), float(_int_reading(_fadd(float(_ifloordiv(yoe, 4)), -float(_ifloordiv(yoe, 100)))))])]))
    mp=_ifloordiv(_int_reading(_fadd(_fmul(5.0, float(doy)), 2.0)), 153); d=_int_reading(_fsum([float(doy), -float(_ifloordiv(_int_reading(_fadd(_fmul(153.0, float(mp)), 2.0)), 5)), 1.0]))
    m=_int_reading(_fadd(float(mp), 3.0 if mp<10 else -9.0)); return (_int_reading(_fadd(float(y), 1.0 if m<=2 else 0.0)), m, d)
def _epoch_from_civil(y, m, d, hour, minute, sec):
    row=ResidentArray([float(y), float(m), float(d), float(hour), float(minute), float(sec)])
    vals=[_int_reading(v) for v in row.to_list()]
    days=_days_from_civil(vals[0], vals[1], vals[2])
    secs=_int_reading(_fsum([_fmul(float(vals[3]), 3600.0), _fmul(float(vals[4]), 60.0), float(vals[5])]))
    return _int_reading(_fsum([_fmul(float(days), 86400.0), float(secs)]))
def make_time(year, mon, day, hour=0, minute=0, sec=0):
    epoch=_epoch_from_civil(year, mon, day, hour, minute, sec); _record_time(epoch); return epoch
class BrokenTime(tuple):
    def __new__(cls, vals): return super().__new__(cls, tuple(vals))
    @property
    def tm_year(self): return self[0]
    @property
    def tm_mon(self): return self[1]
    @property
    def tm_mday(self): return self[2]
    @property
    def tm_hour(self): return self[3]
    @property
    def tm_min(self): return self[4]
    @property
    def tm_sec(self): return self[5]
    @property
    def tm_wday(self): return self[6]
    @property
    def tm_yday(self): return self[7]
    @property
    def tm_isdst(self): return self[8]
def break_time(t):
    entry_stamp=_CLOCK.stamp()
    tv=_int_reading(t); days=_ifloordiv(tv, 86400); rem=_int_reading(_fsum([float(tv), -_fmul(float(days), 86400.0)]))
    hour=_ifloordiv(rem, 3600); minute=_ifloordiv(_imod(rem, 3600), 60); sec=_imod(rem, 60)
    y, m, d=_civil_from_days(days)
    wday=_imod(_int_reading(_fadd(float(days), 3.0)), 7); yday=_int_reading(_fsum([float(days), -float(_days_from_civil(y, 1, 1)), 1.0]))
    recomposed=_epoch_from_civil(y, m, d, hour, minute, sec)
    if _int_reading(recomposed)!=tv: raise ValueError("field-clock time judgement: recomposition mismatch")
    stamp=_CLOCK.stamp()
    if _clock_compare(stamp, entry_stamp)!=1: raise ValueError("field-clock time judgement: entry-to-judgement stamp order")
    if _clock_elapsed(entry_stamp, stamp)<=0.0: raise ValueError("field-clock time judgement: entry-to-judgement elapsed")
    epochs=_TIME_EPOCHS.to_list(); stamps=_TIME_STAMPS.to_list()
    for e, s in zip(epochs, stamps):
        if _int_reading(e)==tv and _clock_compare(stamp, s)!=1: raise ValueError("field-clock time judgement: stamp order")
        if _int_reading(e)==tv and _clock_elapsed(s, stamp)<=0.0: raise ValueError("field-clock time judgement: elapsed")
    _record_time(tv); return BrokenTime((y, m, d, hour, minute, sec, wday, yday, 0))
_WEEKDAYS=("Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday")
_WEEKDAYS_ABBR=("Mon","Tue","Wed","Thu","Fri","Sat","Sun")
_MONTHS=("January","February","March","April","May","June","July","August","September","October","November","December")
_MONTHS_ABBR=("Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec")
_CAL=GuestCalendar("C", {"weekdays": _WEEKDAYS, "months": _MONTHS})
def format_time(fmt, t):
    bt=break_time(t); table=_CAL.table
    rep={"%Y": f"{bt.tm_year:04d}", "%m": f"{bt.tm_mon:02d}", "%d": f"{bt.tm_mday:02d}", "%H": f"{bt.tm_hour:02d}", "%M": f"{bt.tm_min:02d}", "%S": f"{bt.tm_sec:02d}", "%y": f"{_imod(bt.tm_year, 100):02d}", "%j": f"{bt.tm_yday:03d}", "%a": _WEEKDAYS_ABBR[bt.tm_wday], "%A": table["weekdays"][bt.tm_wday], "%b": _MONTHS_ABBR[bt.tm_mon-1], "%B": table["months"][bt.tm_mon-1], "%p": "AM" if bt.tm_hour<12 else "PM", "%%": "%"}
    out=""; i=0
    while i<len(fmt):
        if fmt[i]=="%" and i+1<len(fmt) and fmt[i:i+2] in rep: out+=rep[fmt[i:i+2]]; i+=2
        else: out+=fmt[i]; i+=1
    return out
_LOCALE={"LC_ALL":"C"}
_LOCALE_STAMPS=ResidentArray([])
def setlocale(cat, loc):
    _LOCALE[cat]=loc or "C"; judgement=judge("glibc-locale", True); stamps=_LOCALE_STAMPS.to_list(); stamps.append(float(judgement.stamp)); globals()["_LOCALE_STAMPS"]=ResidentArray(stamps); return _LOCALE[cat]
def getlocale(cat="LC_ALL"): return _LOCALE.get(cat,"C")
def strcoll(a,b): return strcmp(a,b)
# --- rand: the LCG stream stepped in the resident form (SIL-05 form for the guest stream) ---
_RAND_CELL=ResidentArray([1.0])
def srand(seed):
    v=_imod(_int_reading(seed), 2147483648); globals()["_RAND_CELL"]=ResidentArray([float(v or 1)])
def _mul_mod_31(a, b):
    a0=_imod(a, 65536); a1=_imod(_ifloordiv(a, 65536), 65536); b0=_imod(b, 65536); b1=_imod(_ifloordiv(b, 65536), 65536)
    p00=_int_reading(_fmul(float(a0), float(b0))); p01=_int_reading(_fmul(float(a0), float(b1))); p10=_int_reading(_fmul(float(a1), float(b0))); p11=_int_reading(_fmul(float(a1), float(b1)))
    mid=_int_reading(_fmul(_fadd(float(p01), float(p10)), 65536.0)); high=_int_reading(_fmul(float(p11), 4294967296.0))
    return _imod(_int_reading(_fsum([float(_imod(p00, 2147483648)), float(_imod(mid, 2147483648)), float(_imod(high, 2147483648))])), 2147483648)
def rand():
    state=_int_reading(_RAND_CELL.to_list()[0]); nxt=_imod(_int_reading(_fadd(float(_mul_mod_31(1103515245, state)), 12345.0)), 2147483648)
    globals()["_RAND_CELL"]=ResidentArray([float(nxt)]); return int(WaveScalar(float(nxt)).classical)
