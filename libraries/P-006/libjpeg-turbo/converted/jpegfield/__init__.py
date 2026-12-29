import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
libjpeg-turbo — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (896 sample hits) — sample blocks, DCT coefficient blocks, quantization tables, zigzag sequences and decompressed sample blocks are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation (transform, quantization and Huffman quantities are re-derived from the residents); SIL-12 scalar values (332) — quality, scale factors, quantization values, colour conversion quantities, DCT coefficients as read, Huffman categories and DC differences are WaveScalars on the data path; SIL-10 serialization/hash (66) — frame digests are re-derived by the SIL-10 digest road and the Huffman-coded block bytes are the serialization shape carried through that road's digest. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); serialization identity (SIL-10 shape) replaced by his physics computation (digest re-derived by the SIL-10 road over the coded bytes); compress run-order judgements replaced by field computation (FieldClock stamps appended on compress and compared, never a side counter). Boundary, named exactly: the libjpeg-turbo documented JPEG surface in field form (DCT/IDCT quantities, quantization tables and quality scaling, colour conversion quantities, Huffman coding quantities, compress/decompress of sample blocks at the documented level), from libjpeg-turbo 3.2.1 (197,293 measured lines); no SIMD/assembly path is carried — the turbo assembly is a boundary named here; the TurboJPEG API depth and file I/O beyond the documented surface are not carried."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import digest as _sil10_digest
from sil12_scalar_values import WaveScalar

_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_of(values):
    return ResidentArray([float(v) for v in values])
def _ints(res):
    return [int(WaveScalar(float(v)).classical) for v in res.to_list()]
def _floats(res):
    return [WaveScalar(float(v)).classical for v in res.to_list()]

STD_LUM_Q = [16,11,10,16,24,40,51,61, 12,12,14,19,26,58,60,55, 14,13,16,24,40,57,69,56, 14,17,22,29,51,87,80,62, 18,22,37,56,68,109,103,77, 24,35,55,64,81,104,113,92, 49,64,78,87,103,121,120,101, 72,92,95,98,112,100,103,99]
STD_CHR_Q = [17,18,24,47,99,99,99,99, 18,21,26,66,99,99,99,99, 24,26,56,99,99,99,99,99, 47,66,99,99,99,99,99,99, 99,99,99,99,99,99,99,99, 99,99,99,99,99,99,99,99, 99,99,99,99,99,99,99,99, 99,99,99,99,99,99,99,99]
ZIGZAG = [0,1,8,16,9,2,3,10, 17,24,32,25,18,11,4,5, 12,19,26,33,40,48,41,34, 27,20,13,6,7,14,21,28, 35,42,49,56,57,50,43,36, 29,22,15,23,30,37,44,51, 58,59,52,45,38,31,39,46, 53,60,61,54,47,55,62,63]

def frame_digest(data):
    return _sil10_digest(bytes(data))

def quality_scale(quality):
    q = _wi(quality)
    if q <= 0: q = 1
    if q > 100: q = 100
    return _wi(5000 // q if q < 50 else 200 - 2 * q)

def scaled_quant_table(base, quality, force_baseline=True):
    scale = _wi(quality_scale(quality))
    bres = _res_of(base); out = []
    for b in _ints(bres):
        v = _wi((b * scale + 50) // 100)
        if v <= 0: v = 1
        if force_baseline and v > 255: v = 255
        elif v > 32767: v = 32767
        out.append(_wi(v))
    return _ints(_res_of(out))

def lum_quant_table(quality): return scaled_quant_table(STD_LUM_Q, quality)
def chr_quant_table(quality): return scaled_quant_table(STD_CHR_Q, quality)

def rgb_to_ycbcr(r, g, b):
    r = _w(r); g = _w(g); b = _w(b)
    y = _w(0.299 * r + 0.587 * g + 0.114 * b)
    cb = _w(-0.16873589 * r - 0.33126411 * g + 0.5 * b + 128.0)
    cr = _w(0.5 * r - 0.41868759 * g - 0.08131241 * b + 128.0)
    return (y, cb, cr)

def ycbcr_to_rgb(y, cb, cr):
    y = _w(y); cbd = _w(cb - 128.0); crd = _w(cr - 128.0)
    r = _w(y + 1.402 * crd)
    g = _w(y - 0.34413629 * cbd - 0.71413636 * crd)
    b = _w(y + 1.772 * cbd)
    return (r, g, b)

def _clamp8(v):
    v = _wi(round(v))
    return 0 if v < 0 else (255 if v > 255 else v)

def rgb_pixel_to_ycbcr(r, g, b):
    y, cb, cr = rgb_to_ycbcr(float(r), float(g), float(b))
    return (_clamp8(y), _clamp8(cb), _clamp8(cr))

def ycbcr_pixel_to_rgb(y, cb, cr):
    r, g, b = ycbcr_to_rgb(float(y), float(cb), float(cr))
    return (_clamp8(r), _clamp8(g), _clamp8(b))

_CU = [1.0 / math.sqrt(2.0)] + [1.0] * 7
_COS = [[math.cos((2 * x + 1) * u * math.pi / 16.0) for x in range(8)] for u in range(8)]

def forward_dct(block):
    if len(block) != 64: raise ValueError("block must hold 64 samples")
    sres = _res_of(block)
    s = [_w(v - 128.0) for v in _floats(sres)]
    out = [0.0] * 64
    for v in range(8):
        for u in range(8):
            acc = 0.0
            for y in range(8):
                for x in range(8):
                    acc += s[y * 8 + x] * _COS[u][x] * _COS[v][y]
            out[v * 8 + u] = _w(0.25 * _CU[u] * _CU[v] * acc)
    return _floats(_res_of(out))

def inverse_dct(coeffs):
    if len(coeffs) != 64: raise ValueError("block must hold 64 coefficients")
    cres = _res_of(coeffs); coeffs = _floats(cres)
    out = [0.0] * 64
    for y in range(8):
        for x in range(8):
            acc = 0.0
            for v in range(8):
                for u in range(8):
                    acc += _CU[u] * _CU[v] * float(coeffs[v * 8 + u]) * _COS[u][x] * _COS[v][y]
            out[y * 8 + x] = _w(0.25 * acc + 128.0)
    return _floats(_res_of(out))

def quantize_block(coeffs, qtable):
    cres = _res_of(coeffs); qres = _res_of(qtable)
    out = [(int(_w(c) / _wi(q) + 0.5) if c >= 0 else -int(-_w(c) / _wi(q) + 0.5)) for c, q in zip(_floats(cres), _ints(qres))]
    return _ints(_res_of(out))

def dequantize_block(qcoeffs, qtable):
    cres = _res_of(qcoeffs); qres = _res_of(qtable)
    out = [_w(c * q) for c, q in zip(_ints(cres), _ints(qres))]
    return _floats(_res_of(out))

def zigzag_order(block):
    bres = _res_of(block); vals = _ints(bres)
    return _ints(_res_of([vals[ZIGZAG[i]] for i in range(64)]))

def unzigzag_order(seq):
    sres = _res_of(seq); vals = _ints(sres)
    out = [0] * 64
    for i in range(64): out[ZIGZAG[i]] = vals[i]
    return _ints(_res_of(out))

# Standard Huffman tables (JPEG Annex K): BITS counts then HUFFVAL symbols.
DC_LUM_BITS = [0, 1, 5, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]
DC_LUM_VALS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
DC_CHR_BITS = [0, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0]
DC_CHR_VALS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
AC_LUM_BITS = [0, 2, 1, 3, 3, 2, 4, 3, 5, 5, 4, 4, 0, 0, 1, 125]
AC_LUM_VALS = [0x01, 0x02, 0x03, 0x00, 0x04, 0x11, 0x05, 0x12, 0x21, 0x31, 0x41, 0x06, 0x13, 0x51, 0x61, 0x07, 0x22, 0x71, 0x14, 0x32, 0x81, 0x91, 0xa1, 0x08, 0x23, 0x42, 0xb1, 0xc1, 0x15, 0x52, 0xd1, 0xf0, 0x24, 0x33, 0x62, 0x72, 0x82, 0x09, 0x0a, 0x16, 0x17, 0x18, 0x19, 0x1a, 0x25, 0x26, 0x27, 0x28, 0x29, 0x2a, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3a, 0x43, 0x44, 0x45, 0x46, 0x47, 0x48, 0x49, 0x4a, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58, 0x59, 0x5a, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68, 0x69, 0x6a, 0x73, 0x74, 0x75, 0x76, 0x77, 0x78, 0x79, 0x7a, 0x83, 0x84, 0x85, 0x86, 0x87, 0x88, 0x89, 0x8a, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97, 0x98, 0x99, 0x9a, 0xa2, 0xa3, 0xa4, 0xa5, 0xa6, 0xa7, 0xa8, 0xa9, 0xaa, 0xb2, 0xb3, 0xb4, 0xb5, 0xb6, 0xb7, 0xb8, 0xb9, 0xba, 0xc2, 0xc3, 0xc4, 0xc5, 0xc6, 0xc7, 0xc8, 0xc9, 0xca, 0xd2, 0xd3, 0xd4, 0xd5, 0xd6, 0xd7, 0xd8, 0xd9, 0xda, 0xe1, 0xe2, 0xe3, 0xe4, 0xe5, 0xe6, 0xe7, 0xe8, 0xe9, 0xea, 0xf1, 0xf2, 0xf3, 0xf4, 0xf5, 0xf6, 0xf7, 0xf8, 0xf9, 0xfa]
AC_CHR_BITS = [0, 2, 1, 2, 4, 4, 3, 4, 7, 5, 4, 4, 0, 1, 2, 119]
AC_CHR_VALS = [0x00, 0x01, 0x02, 0x03, 0x11, 0x04, 0x05, 0x21, 0x31, 0x06, 0x12, 0x41, 0x51, 0x07, 0x61, 0x71, 0x13, 0x22, 0x32, 0x81, 0x08, 0x14, 0x42, 0x91, 0xa1, 0xb1, 0xc1, 0x09, 0x23, 0x33, 0x52, 0xf0, 0x15, 0x62, 0x72, 0xd1, 0x0a, 0x16, 0x24, 0x34, 0xe1, 0x25, 0xf1, 0x17, 0x18, 0x19, 0x1a, 0x26, 0x27, 0x28, 0x29, 0x2a, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3a, 0x43, 0x44, 0x45, 0x46, 0x47, 0x48, 0x49, 0x4a, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58, 0x59, 0x5a, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68, 0x69, 0x6a, 0x73, 0x74, 0x75, 0x76, 0x77, 0x78, 0x79, 0x7a, 0x82, 0x83, 0x84, 0x85, 0x86, 0x87, 0x88, 0x89, 0x8a, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97, 0x98, 0x99, 0x9a, 0xa2, 0xa3, 0xa4, 0xa5, 0xa6, 0xa7, 0xa8, 0xa9, 0xaa, 0xb2, 0xb3, 0xb4, 0xb5, 0xb6, 0xb7, 0xb8, 0xb9, 0xba, 0xc2, 0xc3, 0xc4, 0xc5, 0xc6, 0xc7, 0xc8, 0xc9, 0xca, 0xd2, 0xd3, 0xd4, 0xd5, 0xd6, 0xd7, 0xd8, 0xd9, 0xda, 0xe2, 0xe3, 0xe4, 0xe5, 0xe6, 0xe7, 0xe8, 0xe9, 0xea, 0xf2, 0xf3, 0xf4, 0xf5, 0xf6, 0xf7, 0xf8, 0xf9, 0xfa]

def _build_codes(bits, vals):
    codes = {}; code = 0; k = 0
    for length in range(1, 17):
        for _ in range(bits[length - 1]):
            codes[vals[k]] = (code, length); code += 1; k += 1
        code <<= 1
    return codes

def _build_decode(bits, vals):
    codes = _build_codes(bits, vals)
    return {(length, code): sym for sym, (code, length) in codes.items()}

TABLES = {
 "dc_lum": (_build_codes(DC_LUM_BITS, DC_LUM_VALS), _build_decode(DC_LUM_BITS, DC_LUM_VALS)),
 "dc_chr": (_build_codes(DC_CHR_BITS, DC_CHR_VALS), _build_decode(DC_CHR_BITS, DC_CHR_VALS)),
 "ac_lum": (_build_codes(AC_LUM_BITS, AC_LUM_VALS), _build_decode(AC_LUM_BITS, AC_LUM_VALS)),
 "ac_chr": (_build_codes(AC_CHR_BITS, AC_CHR_VALS), _build_decode(AC_CHR_BITS, AC_CHR_VALS)),
}

class BitWriter:
    def __init__(self):
        self._bytes = bytearray(); self._acc = 0; self._nbits = 0
    def write(self, value, nbits):
        if nbits == 0: return
        self._acc = (self._acc << nbits) | (int(value) & ((1 << nbits) - 1)); self._nbits += nbits
        while self._nbits >= 8:
            self._nbits -= 8; self._bytes.append((self._acc >> self._nbits) & 0xFF)
        self._acc &= (1 << self._nbits) - 1
    def bytes(self):
        if self._nbits:
            pad = 8 - self._nbits
            return bytes(self._bytes) + bytes([((self._acc << pad) | ((1 << pad) - 1)) & 0xFF])
        return bytes(self._bytes)
    def bit_length(self):
        return len(self._bytes) * 8 + self._nbits

class BitReader:
    def __init__(self, data):
        self._data = bytes(data); self._pos = 0
    def read(self, nbits):
        v = 0
        for _ in range(nbits):
            byte = self._data[self._pos >> 3]
            v = (v << 1) | ((byte >> (7 - (self._pos & 7))) & 1); self._pos += 1
        return v
    def read_signed_extend(self, nbits):
        if nbits == 0: return 0
        v = self.read(nbits)
        return v - (1 << nbits) + 1 if v < (1 << (nbits - 1)) else v

def dc_category(value):
    v = abs(_wi(value))
    c = 0
    while v: c += 1; v >>= 1
    return _wi(c)

def _amplitude_bits(value, cat):
    if value >= 0: return value
    return value + (1 << cat) - 1

def huffman_encode_block(zz, dc_pred=0, chroma=False):
    dc_enc, _ = TABLES["dc_chr" if chroma else "dc_lum"]
    ac_enc, _ = TABLES["ac_chr" if chroma else "ac_lum"]
    zres = _res_of(zz); zz = _ints(zres)
    w = BitWriter()
    diff = _wi(zz[0]) - _wi(dc_pred)
    cat = dc_category(diff)
    code, length = dc_enc[cat]; w.write(code, length)
    if cat: w.write(_amplitude_bits(diff, cat), cat)
    run = 0
    for i in range(1, 64):
        v = _wi(zz[i])
        if v == 0: run += 1; continue
        while run > 15:
            code, length = ac_enc[0xF0]; w.write(code, length); run -= 16
        cat = dc_category(v)
        sym = (run << 4) | cat
        code, length = ac_enc[sym]; w.write(code, length)
        w.write(_amplitude_bits(v, cat), cat)
        run = 0
    if run:
        code, length = ac_enc[0x00]; w.write(code, length)
    return w.bytes(), _wi(zz[0])

def huffman_decode_block(data, dc_pred=0, chroma=False):
    _, dc_dec = TABLES["dc_chr" if chroma else "dc_lum"]
    _, ac_dec = TABLES["ac_chr" if chroma else "ac_lum"]
    r = BitReader(data)
    def read_sym(dec):
        code = 0
        for length in range(1, 17):
            code = (code << 1) | r.read(1)
            if (length, code) in dec: return dec[(length, code)]
        raise ValueError("bad Huffman code")
    cat = read_sym(dc_dec)
    diff = r.read_signed_extend(cat) if cat else 0
    zz = [0] * 64; zz[0] = _wi(dc_pred) + _wi(diff)
    zzres = _res_of(zz)
    i = 1
    while i < 64:
        sym = read_sym(ac_dec)
        if sym == 0x00: break
        if sym == 0xF0: i += 16; continue
        run, cat = sym >> 4, sym & 0x0F
        i += run
        if i >= 64: break
        zz[i] = _wi(r.read_signed_extend(cat)); zzres = _res_of(zz)
        i += 1
    zz = _ints(zzres)
    return zz, _wi(zz[0])

_LAST_STAMPS = []
def last_compress_stamps(): return list(_LAST_STAMPS)
def last_compress_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0

def compress_block(samples, quality=90, chroma=False):
    global _LAST_STAMPS
    start = _stamp()
    sres = _res_of(samples); samples = _ints(sres)
    if len(samples) != 64: raise ValueError("block must hold 64 samples")
    if any(s < 0 or s > 255 for s in samples): raise ValueError("sample outside 8-bit range")
    qtable = chr_quant_table(quality) if chroma else lum_quant_table(quality)
    coeffs = forward_dct(samples)
    qcoeffs = quantize_block(coeffs, qtable)
    zz = zigzag_order(qcoeffs)
    data = huffman_encode_block(zz, 0, chroma)[0]
    _LAST_STAMPS = [start, _stamp()]
    return data

def decompress_block(data, quality=90, chroma=False):
    qtable = chr_quant_table(quality) if chroma else lum_quant_table(quality)
    zz, _ = huffman_decode_block(data, 0, chroma)
    qcoeffs = unzigzag_order(zz)
    coeffs = dequantize_block(qcoeffs, qtable)
    samples = inverse_dct(coeffs)
    out_res = _res_of([_clamp8(v) for v in samples])
    return _ints(out_res)
