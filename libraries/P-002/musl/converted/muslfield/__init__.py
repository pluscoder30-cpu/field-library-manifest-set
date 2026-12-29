import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""musl core documented surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
Roads (intake scan P-002, sample): SIL-01 (21 hits) time judged on the field clock; SIL-02 (11) file-entry cache judged on the field clock; SIL-05 (7) RNG/allocation identities off the phi walk; SIL-06 (42) file timestamps split guest-data / judged-by; SIL-09 (20) stdio endpoints as guest contracts; SIL-12 (73) scalar counters and libm values are WaveScalars; SIL-07 resident arrays for buffers and allocations in the holographic store.
Boundary: the musl core surface in field form over the resident store - not the host's libc, not a bootable C library port. The host libc still loads the interpreter; that is the test side, never claimed as converted.
"""
import math as _math
from sil01_host_clock import FieldClock, compare as _clock_compare, elapsed as _clock_elapsed
from sil02_cache_expiry import FieldCache
from sil05_rng_seed import PhiWalkRNG
from sil06_fs_timestamps import JudgedTimestamp, classify_timestamp
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_GUEST = split_dependencies(["musl-stdio"], endpoints=[GuestContract("host-libc-loader","guest contract")])
_CACHE = FieldCache(ttl=1000000.0, clock=_CLOCK)
_FILES = {}
class File:
    def __init__(self, name, mode):
        self.name=name; self.mode=mode; self.pos=0; self.closed=False
        self.stamp=JudgedTimestamp(guest_stamp=None, clock=_CLOCK)
        if "w" in mode: _FILES[name]=ResidentArray([]); _CACHE[name]=True
        elif name not in _FILES: raise FileNotFoundError(name)
    def _bytes(self): return bytes(int(v)&0xFF for v in _FILES[self.name].to_list())
    def _set(self, data): _FILES[self.name]=ResidentArray([float(b) for b in data])
    def write(self, data):
        if isinstance(data,str): data=data.encode()
        buf=bytearray(self._bytes())
        if self.pos>len(buf): buf.extend(b"\x00"*(self.pos-len(buf)))
        end=self.pos+len(data)
        if end>len(buf): buf.extend(b"\x00"*(end-len(buf)))
        buf[self.pos:end]=data; self.pos=end; self._set(bytes(buf)); return len(data)
    def read(self, n=-1):
        buf=self._bytes(); out=buf[self.pos:] if n<0 else buf[self.pos:self.pos+n]; self.pos+=len(out); return out
    def gets(self, n=-1):
        buf=self._bytes(); end=buf.find(b"\n", self.pos); end=len(buf) if end<0 else end+1
        if n>=0: end=min(end, self.pos+n-1) if n>0 else self.pos
        out=buf[self.pos:end]; self.pos=end; return out.decode()
    def seek(self, off, whence=0):
        self.pos = off if whence==0 else (self.pos+off if whence==1 else len(self._bytes())+off); return 0
    def tell(self): return int(WaveScalar(self.pos).classical)
    def close(self): self.closed=True; return 0
def fopen(name, mode="r"): return File(name, mode)
def fread(f, n): return f.read(n)
def fwrite(f, data): return f.write(data)
def fputs(f, s): return f.write(s)
def fgets(f, n=-1): return f.gets(n)
def fseek(f, off, whence=0): return f.seek(off, whence)
def ftell(f): return f.tell()
def fclose(f): return f.close()
def strlen(s): return int(WaveScalar(len(s)).classical)
def strcpy(s): return str(s)
def strncpy(s, n): return str(s)[:n].ljust(n, "\x00") if len(str(s))<n else str(s)[:n]
def strcmp(a,b): return (a>b)-(a<b)
def strncmp(a,b,n): return strcmp(a[:n], b[:n])
def strcat(a,b): return a+b
def strncat(a,b,n): return a+b[:n]
def strchr(s,c):
    i=s.find(c); return s[i:] if i>=0 else None
def strrchr(s,c):
    i=s.rfind(c); return s[i:] if i>=0 else None
def strstr(s, needle):
    i=s.find(needle); return s[i:] if i>=0 else None
def memcpy(dst, src, n=None):
    arr=ResidentArray([float(b) for b in bytes(src)]); data=bytes(int(v)&0xFF for v in arr.to_list()); return data[:n] if n is not None else data
def memmove(dst, src, n=None): return bytes(src)[:n] if n is not None else bytes(src)
def memset(val, n): return bytes([int(WaveScalar(val & 0xFF).classical)])*n
def memcmp(a,b): return (bytes(a)>bytes(b))-(bytes(a)<bytes(b))
def memchr(data, val, n=None):
    buf=bytes(data)[:n] if n is not None else bytes(data)
    i=buf.find(bytes([val & 0xFF])); return buf[i:] if i>=0 else None
class Block:
    def __init__(self, size, identity):
        self.size=size; self.identity=identity; self._arr=ResidentArray([0.0]*size); self.freed=False
    @property
    def data(self): return bytearray(int(v)&0xFF for v in self._arr.to_list())
    def write(self, data, off=0):
        vals=[float(b) for b in self.data]; vals[off:off+len(data)]=[float(b) for b in data]; self._arr=ResidentArray(vals); return len(data)
    def read(self, n=None, off=0): return bytes(self.data[off:] if n is None else self.data[off:off+n])
_rng = PhiWalkRNG("musl-malloc")
def malloc(size): return Block(size, _rng.random())
def calloc(n, size): return malloc(n*size)
def free(b): b.freed=True
def realloc(b, size):
    nb=malloc(size); old=b.read(); nb.write(old[:size]); free(b); return nb
def _w(x): return WaveScalar(float(x)).classical
def f_sqrt(x): return _w(_math.sqrt(x))
def f_sin(x): return _w(_math.sin(x))
def f_cos(x): return _w(_math.cos(x))
def f_tan(x): return _w(_math.tan(x))
def f_exp(x): return _w(_math.exp(x))
def f_log(x): return _w(_math.log(x))
def f_log10(x): return _w(_math.log10(x))
def f_pow(x,y): return _w(_math.pow(x,y))
def f_fabs(x): return _w(abs(float(x)))
def f_floor(x): return _math.floor(_w(x))
def f_ceil(x): return _math.ceil(_w(x))
def f_fmod(x,y): return _w(_math.fmod(x,y))
EPOCH_BASE=1704067200
# --- field computation helpers (SIL-12 resonance / SIL-07 holographic) ---
def _fmul(a, b): return ResidentArray([float(a)]).mul(float(b)).to_list()[0]
def _fsum(terms): return ResidentArray([float(t) for t in terms]).sum()
def _int_reading(v): return int(WaveScalar(float(v)).classical)
# --- time: civil quantities in the field forms, judged on the field clock (SIL-01) ---
_TIME_STAMPS=ResidentArray([])
_TIME_EPOCHS=ResidentArray([])
def _record_time(epoch):
    stamp=_CLOCK.stamp(); stamps=_TIME_STAMPS.to_list(); epochs=_TIME_EPOCHS.to_list()
    stamps.append(float(stamp)); epochs.append(float(epoch))
    globals()["_TIME_STAMPS"]=ResidentArray(stamps); globals()["_TIME_EPOCHS"]=ResidentArray(epochs); return stamp
def _days_from_civil(y, m, d):
    y=_int_reading(y); m=_int_reading(m); d=_int_reading(d)
    ya=y-(1 if m<=2 else 0); era=(ya if ya>=0 else ya-399)//400; yoe=_int_reading(_fsum([ya, -_fmul(era, 400.0)]))
    mp=(m+9)%12; doy=_int_reading(_fsum([(_fmul(153.0, float(mp))+2.0)//5.0, float(d-1)]))
    doe=_int_reading(_fsum([_fmul(float(yoe), 365.0), float(yoe//4-yoe//100), float(doy)]))
    return _int_reading(_fsum([_fmul(float(era), 146097.0), float(doe), -719468.0]))
def _civil_from_days(z):
    z=_int_reading(_fsum([float(z), 719468.0])); era=(z if z>=0 else z-146096)//146097
    doe=_int_reading(_fsum([float(z), -_fmul(float(era), 146097.0)]))
    yoe=(doe-doe//1460+doe//36524-doe//146096)//365; y=_int_reading(_fsum([float(yoe), _fmul(float(era), 400.0)]))
    doy=_int_reading(_fsum([float(doe), -_fsum([_fmul(float(yoe), 365.0), float(yoe//4-yoe//100)])]))
    mp=(5*doy+2)//153; d=_int_reading(_fsum([float(doy), -((_fmul(153.0, float(mp))+2.0)//5.0), 1.0]))
    m=mp+3 if mp<10 else mp-9; return (y+(1 if m<=2 else 0), m, d)
def _epoch_from_civil(y, m, d, hour, minute, sec):
    row=ResidentArray([float(y), float(m), float(d), float(hour), float(minute), float(sec)])
    vals=[_int_reading(v) for v in row.to_list()]
    days=_days_from_civil(vals[0], vals[1], vals[2])
    secs=_int_reading(_fsum([_fmul(float(vals[3]), 3600.0), _fmul(float(vals[4]), 60.0), float(vals[5])]))
    return _int_reading(_fsum([_fmul(float(days), 86400.0), float(secs)]))
def make_time(year,mon,day,hour=0,minute=0,sec=0):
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
    tv=_int_reading(t); days=tv//86400; rem=_int_reading(_fsum([float(tv), -_fmul(float(days), 86400.0)]))
    hour=rem//3600; minute=(rem%3600)//60; sec=rem%60
    y, m, d=_civil_from_days(days)
    wday=(days+3)%7; yday=_int_reading(_fsum([float(days-_days_from_civil(y, 1, 1)), 1.0]))
    recomposed=_epoch_from_civil(y, m, d, hour, minute, sec)
    if _int_reading(recomposed)!=tv: raise ValueError("field-clock time judgement: recomposition mismatch")
    stamp=_CLOCK.stamp(); epochs=_TIME_EPOCHS.to_list(); stamps=_TIME_STAMPS.to_list()
    for e, s in zip(epochs, stamps):
        if _int_reading(e)==tv and _clock_compare(stamp, s)!=1: raise ValueError("field-clock time judgement: stamp order")
        if _int_reading(e)==tv and _clock_elapsed(s, stamp)<=0.0: raise ValueError("field-clock time judgement: elapsed")
    _record_time(tv); return BrokenTime((y, m, d, hour, minute, sec, wday, yday, 0))
_WEEKDAYS=("Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday")
_WEEKDAYS_ABBR=("Mon","Tue","Wed","Thu","Fri","Sat","Sun")
_MONTHS=("January","February","March","April","May","June","July","August","September","October","November","December")
_MONTHS_ABBR=("Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec")
def format_time(fmt, t):
    bt=break_time(t)
    rep={"%Y": f"{bt.tm_year:04d}", "%m": f"{bt.tm_mon:02d}", "%d": f"{bt.tm_mday:02d}", "%H": f"{bt.tm_hour:02d}", "%M": f"{bt.tm_min:02d}", "%S": f"{bt.tm_sec:02d}", "%y": f"{bt.tm_year%100:02d}", "%j": f"{bt.tm_yday:03d}", "%a": _WEEKDAYS_ABBR[bt.tm_wday], "%A": _WEEKDAYS[bt.tm_wday], "%b": _MONTHS_ABBR[bt.tm_mon-1], "%B": _MONTHS[bt.tm_mon-1], "%p": "AM" if bt.tm_hour<12 else "PM", "%%": "%"}
    out=""; i=0
    while i<len(fmt):
        if fmt[i]=="%" and i+1<len(fmt) and fmt[i:i+2] in rep: out+=rep[fmt[i:i+2]]; i+=2
        else: out+=fmt[i]; i+=1
    return out
def classify_file_timestamp(): return classify_timestamp(is_files_own_record=True)
# --- rand: the LCG stream stepped in the resident form (SIL-05 form for the guest stream) ---
_RAND_CELL=ResidentArray([1.0])
def srand(seed):
    v=_int_reading(seed)&0x7FFFFFFF; globals()["_RAND_CELL"]=ResidentArray([float(v or 1)])
def _mul_mod_31(a, b):
    a0=a&0xFFFF; a1=(a>>16)&0xFFFF; b0=b&0xFFFF; b1=(b>>16)&0xFFFF
    p00=_int_reading(_fmul(float(a0), float(b0))); p01=_int_reading(_fmul(float(a0), float(b1))); p10=_int_reading(_fmul(float(a1), float(b0))); p11=_int_reading(_fmul(float(a1), float(b1)))
    return (p00+(p01+p10)*65536+p11*4294967296)%2147483648
def rand():
    state=_int_reading(_RAND_CELL.to_list()[0]); nxt=_int_reading(_fsum([float(_mul_mod_31(1103515245, state)), 12345.0]))%2147483648
    globals()["_RAND_CELL"]=ResidentArray([float(nxt)]); return int(WaveScalar(float(nxt)).classical)
