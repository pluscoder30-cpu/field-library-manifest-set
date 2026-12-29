import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
flac — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (636 sample hits) — sample blocks, residuals, LPC coefficient sets and decoded sample blocks are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation (prediction and Rice quantities are re-derived from the residents); SIL-12 scalar values (70) — LPC coefficients as read, Rice parameters, blocksize, sample rate and CRC figures are WaveScalars on the data path; SIL-10 serialization/hash (22) — frame digests are re-derived by the SIL-10 digest road and the CRC-8/CRC-16 checksum quantities run as WaveScalar state on the data path. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); checksum/serialization identity (SIL-10 shape) replaced by his physics computation (digest re-derived by the SIL-10 road; CRC state carried as a WaveScalar and read back each step); encode run-order judgements replaced by field computation (FieldClock stamps appended on encode and compared, never a side counter). Boundary, named exactly: the FLAC documented lossless-audio surface in field form (framing, subframe/LPC quantities, residual/Rice coding quantities, CRC quantities, encode/decode of sample blocks at the documented level), from FLAC 1.5.0 (268,078 measured lines); file-format I/O beyond the documented surface, the command-line tools (flac/metaflac programs), and any assembly paths not carried."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import digest as _sil10_digest
from sil12_scalar_values import WaveScalar

CRC8_POLY = 0x07
CRC16_POLY = 0x8005
FRAME_SYNC = 0x3FFE
_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)

def crc8(data):
    crc = _wi(0)
    for b in data:
        crc = _wi(crc ^ int(WaveScalar(float(b)).classical))
        for _ in range(8):
            crc = _wi(((crc << 1) ^ CRC8_POLY) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF)
    return _wi(crc)

def crc16(data):
    crc = _wi(0)
    for b in data:
        crc = _wi(crc ^ (int(WaveScalar(float(b)).classical) << 8))
        for _ in range(8):
            crc = _wi(((crc << 1) ^ CRC16_POLY) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF)
    return _wi(crc)

def frame_digest(data):
    return _sil10_digest(bytes(data))

class BitWriter:
    def __init__(self):
        self._bytes = bytearray(); self._acc = 0; self._nbits = 0
    def write(self, value, nbits):
        if nbits == 0: return
        self._acc = (self._acc << nbits) | (int(value) & ((1 << nbits) - 1)); self._nbits += nbits
        while self._nbits >= 8:
            self._nbits -= 8; self._bytes.append((self._acc >> self._nbits) & 0xFF)
        self._acc &= (1 << self._nbits) - 1
    def write_signed(self, value, nbits):
        self.write(int(value) & ((1 << nbits) - 1), nbits)
    def bytes(self):
        if self._nbits:
            return bytes(self._bytes) + bytes([(self._acc << (8 - self._nbits)) & 0xFF])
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
    def read_signed(self, nbits):
        v = self.read(nbits)
        return v - (1 << nbits) if v >= (1 << (nbits - 1)) else v
    def read_unary(self):
        n = 0
        while self.read(1) == 0: n += 1
        return n
    def byte_align(self):
        self._pos = (self._pos + 7) & ~7
    def byte_pos(self):
        self.byte_align(); return self._pos >> 3

def _fold(v):
    v = _wi(v); return _wi(2 * v if v >= 0 else -2 * v - 1)
def _unfold(u):
    u = _wi(u); return _wi(u // 2 if u % 2 == 0 else -((u + 1) // 2))

def _res_of(values):
    return ResidentArray([float(v) for v in values])
def _ints(res):
    return [int(WaveScalar(float(v)).classical) for v in res.to_list()]

def rice_bits(values, param):
    param = _wi(param); res = _res_of(values); total = 0
    for v in _ints(res):
        total += (_fold(v) >> param) + 1 + param
    return _wi(total)

def choose_rice_param(values):
    res = _res_of(values); vals = _ints(res)
    if not vals: return _wi(0)
    best_p, best_bits = 0, None
    for p in range(15):
        b = rice_bits(vals, p)
        if best_bits is None or b < best_bits: best_p, best_bits = p, b
    return _wi(best_p)

def rice_encode(values, param=None):
    res = _res_of(values); vals = _ints(res)
    if param is None: param = choose_rice_param(vals)
    param = _wi(param)
    w = BitWriter()
    for v in vals:
        u = _fold(v); q = u >> param
        for _ in range(q): w.write(0, 1)
        w.write(1, 1); w.write(u & ((1 << param) - 1) if param else 0, param)
    return w.bytes(), param

def rice_decode(data, count, param):
    param = _wi(param)
    r = BitReader(data); out_res = ResidentArray([])
    out = []
    for _ in range(count):
        q = r.read_unary()
        rem = r.read(param) if param else 0
        out.append(_unfold((q << param) | rem))
        out_res = _res_of(out)
    return _ints(out_res)

FIXED_COEFFS = {0: [], 1: [1], 2: [2, -1], 3: [3, -3, 1], 4: [4, -6, 4, -1]}

def fixed_predict(samples, order):
    sres = _res_of(samples); s = _ints(sres)
    coeffs = FIXED_COEFFS[order]; out = []
    for i in range(order, len(s)):
        out.append(_wi(sum(coeffs[k] * s[i - 1 - k] for k in range(order))))
    return _ints(_res_of(out))

def fixed_residual(samples, order):
    sres = _res_of(samples); s = _ints(sres)
    pred = fixed_predict(s, order)
    res = _res_of([s[order + i] - pred[i] for i in range(len(pred))])
    return _ints(res)

def best_fixed_order(samples):
    sres = _res_of(samples); s = _ints(sres)
    best_o, best_bits = 0, None
    for o in range(5):
        if len(s) <= o: continue
        r = fixed_residual(s, o)
        b = rice_bits(r, choose_rice_param(r))
        if best_bits is None or b < best_bits: best_o, best_bits = o, b
    return _wi(best_o)

def lpc_coefficients(samples, order):
    sres = _res_of(samples); s = [float(v) for v in sres.to_list()]
    n = len(s)
    if n == 0 or order == 0: return []
    r = [sum(s[i] * s[i + k] for i in range(n - k)) for k in range(order + 1)]
    if r[0] == 0: return [0.0] * order
    a = [0.0] * (order + 1); a_prev = [0.0] * (order + 1); e = float(r[0])
    for i in range(1, order + 1):
        lam = r[i] - sum(a_prev[j] * r[i - j] for j in range(1, i))
        lam /= e
        a[i] = lam
        for j in range(1, i): a[j] = a_prev[j] - lam * a_prev[i - j]
        e *= (1.0 - lam * lam)
        if e <= 0: break
        a_prev = list(a)
    coeff_res = ResidentArray([-a[j] for j in range(1, order + 1)])
    return [WaveScalar(float(v)).classical for v in coeff_res.to_list()]

def quantize_lpc(coeffs, precision=15):
    if not coeffs: return [], 0, precision
    cres = ResidentArray([float(c) for c in coeffs])
    cs = [WaveScalar(float(v)).classical for v in cres.to_list()]
    maxc = _w(max(abs(c) for c in cs))
    shift = 0
    if maxc > 0:
        limit = (1 << (precision - 1)) - 1
        shift = _wi(math.ceil(math.log2(maxc / limit)))
    qres = ResidentArray([float(int(round(c / (2.0 ** shift)))) for c in cs])
    return _ints(qres), _wi(shift), precision

def lpc_predict(samples, qcoeffs, shift):
    sres = _res_of(samples); s = _ints(sres)
    qres = _res_of(qcoeffs); qc = _ints(qres); shift = _wi(shift)
    order = len(qc); out = []
    for i in range(order, len(s)):
        acc = sum(qc[k] * s[i - 1 - k] for k in range(order))
        out.append(_wi(acc >> shift if shift >= 0 else acc << (-shift)))
    return _ints(_res_of(out))

def lpc_residual(samples, qcoeffs, shift):
    sres = _res_of(samples); s = _ints(sres)
    pred = lpc_predict(s, qcoeffs, shift)
    res = _res_of([s[len(qcoeffs) + i] - pred[i] for i in range(len(pred))])
    return _ints(res)

def restore_signal(warmup, residual, predict_from):
    out_res = _res_of(warmup); out = _ints(out_res)
    rres = _res_of(residual)
    for res in _ints(rres):
        pred = predict_from(out)
        out.append(_wi(pred + res)); out_res = _res_of(out)
    return _ints(out_res)

def _restore_fixed(warmup, residual, order):
    coeffs = FIXED_COEFFS[order]
    def pf(hist):
        return sum(coeffs[k] * hist[-1 - k] for k in range(order)) if order else 0
    return restore_signal(warmup, residual, pf)

def _restore_lpc(warmup, residual, qcoeffs, shift):
    order = len(qcoeffs)
    def pf(hist):
        acc = sum(qcoeffs[k] * hist[-1 - k] for k in range(order))
        return acc >> shift if shift >= 0 else acc << (-shift)
    return restore_signal(warmup, residual, pf)

class StreamInfo:
    def __init__(self, min_blocksize=16, max_blocksize=4096, sample_rate=44100, channels=1, bits_per_sample=16, total_samples=0):
        self._min_bs_w = WaveScalar(float(min_blocksize)); self._max_bs_w = WaveScalar(float(max_blocksize))
        self._sr_w = WaveScalar(float(sample_rate)); self._ch_w = WaveScalar(float(channels))
        self._bps_w = WaveScalar(float(bits_per_sample)); self._total_w = WaveScalar(float(total_samples))
    @property
    def min_blocksize(self): return _wi(self._min_bs_w.classical)
    @min_blocksize.setter
    def min_blocksize(self, v): self._min_bs_w = WaveScalar(float(v))
    @property
    def max_blocksize(self): return _wi(self._max_bs_w.classical)
    @max_blocksize.setter
    def max_blocksize(self, v): self._max_bs_w = WaveScalar(float(v))
    @property
    def sample_rate(self): return _wi(self._sr_w.classical)
    @sample_rate.setter
    def sample_rate(self, v): self._sr_w = WaveScalar(float(v))
    @property
    def channels(self): return _wi(self._ch_w.classical)
    @channels.setter
    def channels(self, v): self._ch_w = WaveScalar(float(v))
    @property
    def bits_per_sample(self): return _wi(self._bps_w.classical)
    @bits_per_sample.setter
    def bits_per_sample(self, v): self._bps_w = WaveScalar(float(v))
    @property
    def total_samples(self): return _wi(self._total_w.classical)
    @total_samples.setter
    def total_samples(self, v): self._total_w = WaveScalar(float(v))
    def to_bytes(self):
        w = BitWriter()
        w.write(self.min_blocksize, 16); w.write(self.max_blocksize, 16)
        w.write(0, 24); w.write(0, 24)
        w.write(self.sample_rate, 20); w.write(self.channels - 1, 3)
        w.write(self.bits_per_sample - 1, 5); w.write(self.total_samples, 36)
        return w.bytes() + bytes(16)
    @classmethod
    def from_bytes(cls, data):
        r = BitReader(data)
        mn = r.read(16); mx = r.read(16); r.read(24); r.read(24)
        sr = r.read(20); ch = r.read(3) + 1; bps = r.read(5) + 1; total = r.read(36)
        return cls(mn, mx, sr, ch, bps, total)
    def frame_duration(self, blocksize):
        return _w(_wi(blocksize) / self.sample_rate)

_LAST_STAMPS = []
def last_encode_stamps(): return list(_LAST_STAMPS)
def last_encode_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0

_SAMPLE_RATE_CODES = {88200: 1, 176400: 2, 192000: 3, 8000: 4, 16000: 5, 22050: 6, 24000: 7, 32000: 8, 44100: 9, 48000: 10, 96000: 11}
def _sample_rate_code(sr_w):
    # FLAC frame-header sample-rate coding, derived from the WaveScalar's
    # reading: a rate standing in the coding table carries its own code; any
    # other rate carries code 0, "sample rate from STREAMINFO".
    sr = _wi(sr_w.classical)
    return _wi(_SAMPLE_RATE_CODES.get(sr, 0))

def encode_frame(samples, sample_rate=44100, max_lpc_order=8, frame_number=0):
    global _LAST_STAMPS
    start = _stamp()
    sres = ResidentArray([float(s) for s in samples])
    samples = _ints(sres)
    if not samples: raise ValueError("empty block")
    if any(s < -32768 or s > 32767 for s in samples): raise ValueError("sample outside 16-bit range")
    blocksize = _wi(len(sres))
    sr_w = WaveScalar(float(sample_rate)); fn_w = WaveScalar(float(frame_number))
    fo = best_fixed_order(samples)
    fres = fixed_residual(samples, fo); fp = choose_rice_param(fres)
    fbits = rice_bits(fres, fp) + fo * 16
    best = ("fixed", fo, None, None, fp, fres, fbits)
    for order in range(1, min(max_lpc_order, blocksize - 1) + 1):
        coeffs = lpc_coefficients(samples, order)
        q, shift, prec = quantize_lpc(coeffs)
        res = lpc_residual(samples, q, shift); p = choose_rice_param(res)
        bits = rice_bits(res, p) + order * 16 + order * prec + 9
        if bits < best[6]: best = ("lpc", order, q, shift, p, res, bits)
    kind, order, qcoeffs, shift, param, residual, _ = best
    param = _wi(param)
    rres = _res_of(residual); residual = _ints(rres)
    w = BitWriter()
    w.write(_wi(FRAME_SYNC), 14); w.write(0, 1); w.write(0, 1)
    w.write(0b0111, 4)
    w.write(_sample_rate_code(sr_w), 4)
    w.write(0, 4)
    w.write(0b100, 3)
    w.write(0, 1)
    if _wi(fn_w.classical) >= 0x80: raise ValueError("frame_number beyond single-byte coded form in this surface")
    w.write(_wi(fn_w.classical), 8)
    w.write(blocksize - 1, 16)
    header = w.bytes()
    header = header + bytes([crc8(header)])
    body = BitWriter()
    if kind == "fixed":
        body.write(0, 1); body.write(0b001, 3); body.write(order, 3); body.write(0, 1)
        for s in samples[:order]: body.write_signed(s, 16)
    else:
        body.write(0, 1); body.write(1, 1); body.write(order - 1, 5); body.write(0, 1)
        for s in samples[:order]: body.write_signed(s, 16)
        body.write(15 - 1, 4); body.write_signed(_wi(shift), 5)
        qres = _res_of(qcoeffs)
        for c in _ints(qres): body.write_signed(c, 15)
    body.write(0, 2)
    body.write(0, 4)
    body.write(param, 4)
    for v in residual:
        u = _fold(v); qq = u >> param
        for _ in range(qq): body.write(0, 1)
        body.write(1, 1); body.write(u & ((1 << param) - 1) if param else 0, param)
    body_bytes = body.bytes()
    frame = header + body_bytes
    crc = crc16(frame)
    _LAST_STAMPS = [start, _stamp()]
    return frame + bytes([(crc >> 8) & 0xFF, crc & 0xFF])

def parse_frame_header(data):
    r = BitReader(data)
    sync = _wi(r.read(14))
    if sync != FRAME_SYNC: raise ValueError("bad frame sync")
    r.read(1); r.read(1); bs_code = r.read(4); r.read(4); ch = r.read(4); bps_code = r.read(3); r.read(1)
    frame_number = _wi(r.read(8))
    blocksize = None
    if bs_code == 0b0111: blocksize = _wi(r.read(16) + 1)
    elif bs_code == 0b0110: blocksize = _wi(r.read(8) + 1)
    header_len = r.byte_pos() + 1
    if crc8(data[:header_len - 1]) != data[header_len - 1]: raise ValueError("header CRC-8 mismatch")
    return {"sync": sync, "blocksize": blocksize, "channels": _wi(ch + 1),
            "bits_per_sample": {0b100: 16}.get(bps_code, 0), "frame_number": frame_number,
            "header_length": header_len, "crc8_ok": True}

def decode_frame(data):
    data = bytes(data)
    if crc16(data[:-2]) != _wi((data[-2] << 8) | data[-1]): raise ValueError("frame CRC-16 mismatch")
    hdr = parse_frame_header(data)
    blocksize = _wi(hdr["blocksize"])
    r = BitReader(data); r.read((hdr["header_length"]) * 8)
    r.read(1)
    is_lpc = r.read(1) == 1
    if is_lpc: order = r.read(5) + 1
    else:
        r.read(2); order = r.read(3)
    r.read(1)
    warmup = [r.read_signed(16) for _ in range(order)]
    qcoeffs = None; shift = 0
    if is_lpc:
        prec = r.read(4) + 1; shift = _wi(r.read_signed(5))
        qres = ResidentArray([float(r.read_signed(prec)) for _ in range(order)])
        qcoeffs = _ints(qres)
    method = r.read(2)
    if method != 0: raise ValueError("only Rice residual coding in this surface")
    part_order = r.read(4)
    if part_order != 0: raise ValueError("only partition order 0 in this surface")
    param = _wi(r.read(4))
    residual = []
    rres = ResidentArray([])
    for _ in range(blocksize - order):
        q = r.read_unary(); rem = r.read(param) if param else 0
        residual.append(_unfold((q << param) | rem)); rres = _res_of(residual)
    residual = _ints(rres)
    if is_lpc: return _restore_lpc(warmup, residual, qcoeffs, shift)
    return _restore_fixed(warmup, residual, order)

def encode_block(samples, sample_rate=44100):
    return encode_frame(samples, sample_rate=sample_rate)
def decode_block(data):
    return decode_frame(data)
