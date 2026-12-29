import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
fits converted, field form. Status: RUN. CONCEPT-BUILT field-native FITS (header cards, HDU structure, image data read/write at the documented format surface). Astropy named as priced concrete home, not ridden. Data values pass ResidentArray/WaveScalar readback before packing and after unpacking; counts and checksum are resident sums; header numeric card values are WaveScalar readbacks."""
import math, struct

from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res(vals): return [_w(v) for v in ResidentArray([float(v) for v in vals]).to_list()]
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0


BLOCK=2880
def format_card(key, value):
    _run_stamp()
    if isinstance(value, bool): v=("T" if value else "F").rjust(20)
    elif isinstance(value, int): v=str(_wi(value)).rjust(20)
    elif isinstance(value, float): v=repr(_w(value)).rjust(20)
    else: v="'" + str(value).ljust(8) + "'"
    return (str(key).ljust(8) + "= " + v).ljust(80)[:80]
def _header_bytes(cards):
    s="".join(cards) + "END".ljust(80)
    s=s.ljust(((len(s)+BLOCK-1)//BLOCK)*BLOCK)
    return s.encode("ascii")
def write_fits(data, extra=None):
    _run_stamp(); vals=[_wi(v) for v in ResidentArray([float(v) for v in data]).to_list()] if data else []
    cards=[format_card("SIMPLE",True),format_card("BITPIX",16),format_card("NAXIS",1),format_card("NAXIS1",_count(vals))]
    if extra:
        for k,v in extra.items(): cards.append(format_card(k,v))
    body=struct.pack(">"+ "h"*len(vals), *vals) if vals else b""
    body=body.ljust(((len(body)+BLOCK-1)//BLOCK)*BLOCK, b"\x00") if body else body
    return _header_bytes(cards)+body
def read_fits(blob):
    _run_stamp(); cards={}; pos=0
    while True:
        block=blob[pos:pos+BLOCK].decode("ascii"); pos+=BLOCK; done=False
        for i in range(0,BLOCK,80):
            card=block[i:i+80]; key=card[:8].strip()
            if key=="END": done=True; break
            if card[8:10]=="= ":
                raw=card[10:].strip()
                if raw.startswith("'"): val=raw.strip("'").strip()
                elif raw in ("T","F"): val=(raw=="T")
                else:
                    try: val=_wi(int(raw))
                    except ValueError: val=_w(float(raw))
                cards[key]=val
        if done: break
    n=_wi(cards.get("NAXIS1",0)); raw=blob[pos:pos+2*n]
    data=[_wi(v) for v in ResidentArray([float(v) for v in struct.unpack(">"+"h"*n, raw)]).to_list()] if n else []
    return cards, data
def header_size(blob):
    _run_stamp(); cards,data=read_fits(blob); return _wi(len(blob)-2880*((len(data)*2+2879)//2880)) if data else _wi(len(blob))
def data_checksum(data):
    _run_stamp(); return _sum(data)
def pixel_count(data):
    _run_stamp(); return _count(data)
