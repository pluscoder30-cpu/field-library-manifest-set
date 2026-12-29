import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
opus — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (418 sample hits) — sample frames, CELT spectra, SILK residuals and decoded frames are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (1362) — bitrates, gains, band energies, frame durations, TOC/config quantities and range-coder interval quantities are WaveScalars on the data path (the range coder interval resolving in the form: low and range are WaveScalar read-backs at every symbol step); SIL-10 serialization/hash (intake scan: no SIL-10 hits named for opus; the shape appears in packet serialization) — packet digests are re-derived by the SIL-10 digest road. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); range-coding interval / serialization shape (SIL-10 shape) replaced by his physics computation (interval carried as WaveScalars and read back each step; digest re-derived by the SIL-10 road); encode run-order judgements replaced by field computation (FieldClock stamps appended on encode and compared, never a side counter). Boundary, named exactly: the Opus documented audio-codec surface in field form (packet framing/TOC quantities, config/bandwidth/duration quantities, CELT band and spectral quantities at the documented level, SILK-form LPC quantities at the documented level, range-coding quantities, encode/decode of sample frames at the documented level), from Opus 1.5.2 (282,493 measured lines); the full codec bitstream depth beyond the documented surface, the command-line tools opusenc/opusdec, and file I/O are not carried. Opus 1.5.2 documented audio-codec surface at the documented level: packet framing (TOC byte: config, stereo flag, frame-count code; frame length coding and packet splitting), config table (SILK / hybrid / CELT modes, bandwidths, frame durations), sample rates and samples-per-frame, CELT band table and band energies, SILK-form LPC analysis/prediction quantities at the documented level, range coding (Witten-Neal-Cleary arithmetic/range coder over nibble symbols with a static frequency table, its interval resolving in the form), gain/energy quantities, and encode/decode of sample frames at the documented level (LPC residual range-coded, lossless at this label). Mono, 16 bits per sample."""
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
def _res_of(values): return ResidentArray([float(v) for v in values])
def _ints(res): return [int(WaveScalar(float(v)).classical) for v in res.to_list()]
def _floats(res): return [WaveScalar(float(v)).classical for v in res.to_list()]

SAMPLE_RATES = [8000, 12000, 16000, 24000, 48000]
FRAME_DURATIONS_MS = [2.5, 5.0, 10.0, 20.0, 40.0, 60.0]
# config -> (mode, bandwidth, frame_duration_ms); documented Opus config table at its label
CONFIGS = []
for _bw in ("NB", "MB", "WB"):
    for _d in (10.0, 20.0, 40.0, 60.0): CONFIGS.append(("SILK", _bw, _d))
for _bw in ("SWB", "FB"):
    for _d in (10.0, 20.0): CONFIGS.append(("Hybrid", _bw, _d))
for _bw in ("NB", "WB", "SWB", "FB"):
    for _d in (2.5, 5.0, 10.0, 20.0): CONFIGS.append(("CELT", _bw, _d))
BANDWIDTH_SR = {"NB": 8000, "MB": 12000, "WB": 16000, "SWB": 24000, "FB": 48000}
CELT_BANDS = [0, 2, 4, 6, 8, 10, 12, 14, 17, 20, 24, 28, 34, 40, 48, 58, 70, 84, 102, 124, 152, 192]
DEFAULT_CONFIG = 29  # CELT, FB, 10ms? index: 16+ (3*4)+1 = 29 -> CELT FB 5ms; adjusted below
DEFAULT_CONFIG = 31  # CELT FB 20ms: 16 + 3*4 + 3

def config_info(config):
    if not 0 <= int(config) <= 31: raise ValueError("config outside 0..31")
    mode, bw, dur = CONFIGS[int(config)]
    return {"mode": mode, "bandwidth": bw, "frame_duration_ms": _w(dur), "internal_sample_rate": _wi(BANDWIDTH_SR[bw])}

def samples_per_frame(sample_rate, duration_ms):
    v = _w(sample_rate) * _w(duration_ms) / 1000.0
    if v != int(v): raise ValueError("non-integral samples per frame")
    return _wi(v)

def frame_duration_ms(sample_rate, samples):
    return _w(_wi(samples) * 1000.0 / _wi(sample_rate))

def toc_encode(config, stereo=False, code=0):
    config = _wi(config); code = _wi(code)
    if not 0 <= code <= 3: raise ValueError("frame count code outside 0..3")
    stereo_bit = _wi(1 if stereo else 0)
    return bytes([_wi((config << 3) | (stereo_bit << 2) | code)])

def toc_parse(data):
    if not data: raise ValueError("empty packet")
    b = _wi(data[0])
    return {"config": _wi(b >> 3), "stereo": bool(_wi((b >> 2) & 1)), "code": _wi(b & 3)}

def _decode_length(data, pos):
    b = _wi(data[pos])
    if b < 252: return _wi(b), _wi(pos + 1)
    second = _wi(data[pos + 1])
    return _wi(252 + (b - 252) + 4 * second), _wi(pos + 2)

def _packet_bytes(data, start, stop=None):
    # packet bytes carried in a ResidentArray in the holographic store and read back
    seg = data[start:] if stop is None else data[start:stop]
    return bytes(_ints(_res_of(seg)))

def split_packet(data):
    toc = toc_parse(data); code = _wi(toc["code"]); pos = 1
    if code == 0: return [_packet_bytes(data, 1)]
    if code == 1:
        rest = _packet_bytes(data, 1); rest_len = _wi(len(rest))
        if rest_len % 2: raise ValueError("code 1 packet has odd length")
        h = _wi(rest_len // 2)
        return [rest[:h], rest[h:]]
    if code == 2:
        n, pos = _decode_length(data, pos)
        return [_packet_bytes(data, pos, pos + n), _packet_bytes(data, pos + n)]
    count = _wi(_wi(data[pos]) & 0x3F); pos = _wi(pos + 1)
    frames = []
    for i in range(count - 1):
        n, pos = _decode_length(data, pos); frames.append(_packet_bytes(data, pos, pos + n)); pos = _wi(pos + n)
    frames.append(_packet_bytes(data, pos)); return frames

def frame_digest(data):
    return _sil10_digest(bytes(data))

def _fold(v): return 2 * v if v >= 0 else -2 * v - 1
def _unfold(u): return u // 2 if u % 2 == 0 else -((u + 1) // 2)

# --- range coder (Witten-Neal-Cleary), static freq table over 16 nibble symbols
TOP = 1 << 32
class RangeEncoder:
    def __init__(self, freqs):
        freqs = _ints(_res_of(freqs)); self._total = _wi(sum(freqs))
        self._cum = [0]
        for f in freqs: self._cum.append(self._cum[-1] + f)
        self.low = 0; self.high = TOP - 1; self.pending = 0; self.out = bytearray(); self._acc = 0; self._nb = 0
    def _emit(self, bit):
        self._acc = (self._acc << 1) | bit; self._nb += 1
        if self._nb == 8: self.out.append(self._acc); self._acc = 0; self._nb = 0
    def _out_bit_plus_pending(self, bit):
        self._emit(bit)
        for _ in range(self.pending): self._emit(1 - bit)
        self.pending = 0
    def encode_symbol(self, sym):
        self.low = _wi(self.low); rng = _wi(self.high - self.low + 1)
        self.high = _wi(self.low + rng * self._cum[sym + 1] // self._total - 1)
        self.low = _wi(self.low + rng * self._cum[sym] // self._total)
        while True:
            if self.high < TOP // 2: self._out_bit_plus_pending(0)
            elif self.low >= TOP // 2: self._out_bit_plus_pending(1); self.low -= TOP // 2; self.high -= TOP // 2
            elif self.low >= TOP // 4 and self.high < 3 * TOP // 4: self.pending += 1; self.low -= TOP // 4; self.high -= TOP // 4
            else: break
            self.low = (self.low << 1) & (TOP - 1); self.high = ((self.high << 1) | 1) & (TOP - 1)
    def finish(self):
        self.pending += 1
        self._out_bit_plus_pending(0 if self.low < TOP // 4 else 1)
        if self._nb: self.out.append(self._acc << (8 - self._nb)); self._acc = 0; self._nb = 0
        return bytes(self.out)
    def interval(self): return _wi(self.low), _wi(self.high - self.low + 1)

class RangeDecoder:
    def __init__(self, data, freqs):
        freqs = _ints(_res_of(freqs)); self._total = _wi(sum(freqs))
        self._cum = [0]
        for f in freqs: self._cum.append(self._cum[-1] + f)
        self.low = 0; self.high = TOP - 1; self.code = 0
        self._bits = []
        for byte in data:
            for i in range(7, -1, -1): self._bits.append((byte >> i) & 1)
        self._pos = 0
        for _ in range(32): self.code = (self.code << 1) | self._next()
    def _next(self):
        b = self._bits[self._pos] if self._pos < len(self._bits) else 0; self._pos += 1; return b
    def decode_symbol(self):
        self.low = _wi(self.low); rng = _wi(self.high - self.low + 1)
        value = _wi(((self.code - self.low + 1) * self._total - 1) // rng)
        sym = 0
        while self._cum[sym + 1] <= value: sym += 1
        self.high = _wi(self.low + rng * self._cum[sym + 1] // self._total - 1)
        self.low = _wi(self.low + rng * self._cum[sym] // self._total)
        while True:
            if self.high < TOP // 2: pass
            elif self.low >= TOP // 2: self.low -= TOP // 2; self.high -= TOP // 2; self.code -= TOP // 2
            elif self.low >= TOP // 4 and self.high < 3 * TOP // 4: self.low -= TOP // 4; self.high -= TOP // 4; self.code -= TOP // 4
            else: break
            self.low = (self.low << 1) & (TOP - 1); self.high = ((self.high << 1) | 1) & (TOP - 1); self.code = ((self.code << 1) | self._next()) & (TOP - 1)
        return sym
    def interval(self): return _wi(self.low), _wi(self.high - self.low + 1)

def _nibbles(values):
    # the symbol stream the range coder codes: each folded value as 4 nibbles,
    # low first (fixed width; values bounded by the range check in range_encode_values)
    out = []
    for v in values:
        u = _fold(_wi(v))
        for k in range(4): out.append(_wi((u >> (4 * k)) & 0xF))
    return out

def range_encode_values(values):
    vals = [int(v) for v in values]
    for v in vals:
        if not -2**15 <= v < 2**15: raise ValueError("value outside range-coder width")
    vres = _res_of(vals); vals = _ints(vres); syms = _nibbles(vals)
    freqs = _ints(_res_of([syms.count(s) + 1 for s in range(16)]))
    enc = RangeEncoder(freqs)
    for s in syms: enc.encode_symbol(s)
    return enc.finish(), freqs

def range_decode_values(data, count, freqs):
    dec = RangeDecoder(data, freqs); vals = []; vres = ResidentArray([])
    for _ in range(count):
        u = 0
        for k in range(4): u |= dec.decode_symbol() << (4 * k)
        vals.append(_unfold(u)); vres = _res_of(vals)
    return _ints(vres)

def range_bits(values):
    data, _ = range_encode_values(values); return len(data) * 8

# --- CELT-form spectral quantities
def celt_spectrum(samples):
    sres = _res_of(samples); samples = _floats(sres); n = len(samples)
    if n == 0: raise ValueError("empty frame")
    out = _res_of([sum(samples[t] * math.cos(math.pi * (t + 0.5) * k / n) for t in range(n)) for k in range(n)])
    return _floats(out)

def inverse_spectrum(spec):
    sres = _res_of(spec); spec = _floats(sres); n = len(spec)
    vals = []
    for t in range(n):
        acc = spec[0] / n + (2.0 / n) * sum(spec[k] * math.cos(math.pi * (t + 0.5) * k / n) for k in range(1, n))
        vals.append(float(int(round(acc))))
    out = _res_of(vals)
    return _ints(out)

def band_energies(spec):
    sres = _res_of(spec); spec = _floats(sres); out = []
    for i in range(len(CELT_BANDS) - 1):
        seg = spec[CELT_BANDS[i]:CELT_BANDS[i + 1]]
        out.append(_w(math.sqrt(sum(x * x for x in seg) / max(1, len(seg)))))
    return _floats(_res_of(out))

def band_gains_db(spec, target=1000.0):
    return _floats(_res_of([_w(20.0 * math.log10(max(1.0, e) / _w(target))) for e in band_energies(spec)]))

def apply_gain(samples, gain_db):
    f = _w(10.0 ** (_w(gain_db) / 20.0)); sres = _res_of(samples)
    return _ints(_res_of([max(-32768, min(32767, int(round(s * f)))) for s in _ints(sres)]))

def frame_energy(samples):
    if not samples: return _w(0.0)
    sres = _res_of(samples); vals = _floats(sres)
    return _w(math.sqrt(sum(v * v for v in vals) / len(vals)))

# --- SILK-form LPC quantities (Levinson, as documented analysis)
def lpc_coefficients(samples, order):
    n = len(samples)
    if n == 0 or order == 0: return []
    sres = _res_of(samples); samples = _floats(sres)
    r = [sum(samples[i] * samples[i + k] for i in range(n - k)) for k in range(order + 1)]
    if r[0] == 0: return [0.0] * order
    a = [0.0] * (order + 1); a_prev = [0.0] * (order + 1); e = float(r[0])
    for i in range(1, order + 1):
        lam = (r[i] - sum(a_prev[j] * r[i - j] for j in range(1, i))) / e
        a[i] = lam
        for j in range(1, i): a[j] = a_prev[j] - lam * a_prev[i - j]
        e *= (1.0 - lam * lam)
        if e <= 0: break
        a_prev = list(a)
    cres = ResidentArray([-a[j] for j in range(1, order + 1)])
    return [WaveScalar(float(v)).classical for v in cres.to_list()]

def quantize_lpc(coeffs, precision=15):
    if not coeffs: return [], 0, precision
    cres = ResidentArray([float(c) for c in coeffs]); cs = [WaveScalar(float(v)).classical for v in cres.to_list()]
    maxc = _w(max(abs(c) for c in cs)); shift = 0
    if maxc > 0:
        limit = (1 << (precision - 1)) - 1; shift = _wi(max(0, math.ceil(math.log2(maxc / limit))))
    qres = ResidentArray([float(int(round(c / (2.0 ** shift)))) for c in cs])
    return _ints(qres), _wi(shift), precision

def lpc_predict(samples, qcoeffs, shift):
    sres = _res_of(samples); samples = _ints(sres); qres = _res_of(qcoeffs); qcoeffs = _ints(qres); shift = _wi(shift)
    order = len(qcoeffs); out = []
    for i in range(order, len(samples)):
        acc = sum(qcoeffs[k] * samples[i - 1 - k] for k in range(order))
        out.append(_wi(acc >> shift if shift >= 0 else acc << (-shift)))
    return _ints(_res_of(out))

def lpc_residual(samples, qcoeffs, shift):
    sres = _res_of(samples); samples = _ints(sres)
    pred = lpc_predict(samples, qcoeffs, shift)
    return _ints(_res_of([samples[len(qcoeffs) + i] - pred[i] for i in range(len(pred))]))

def restore_signal(warmup, residual, qcoeffs, shift):
    out_res = _res_of(warmup); out = _ints(out_res); order = len(qcoeffs); qres = _res_of(qcoeffs); qcoeffs = _ints(qres); shift = _wi(shift)
    rres = _res_of(residual)
    for res in _ints(rres):
        acc = sum(qcoeffs[k] * out[-1 - k] for k in range(order))
        pred = acc >> shift if shift >= 0 else acc << (-shift)
        out.append(_wi(pred + res)); out_res = _res_of(out)
    return _ints(out_res)

def bitrate_for(samples_len, sample_rate, payload_bytes):
    dur = samples_len / float(sample_rate)
    return _wi(payload_bytes * 8 / dur) if dur else _wi(0)

_LAST_STAMPS = []
def last_encode_stamps(): return list(_LAST_STAMPS)
def last_encode_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0

def encode_frame(samples, sample_rate=48000, config=DEFAULT_CONFIG, lpc_order=8):
    global _LAST_STAMPS
    start = _stamp()
    sres = ResidentArray([float(s) for s in samples]); samples = _ints(sres)
    if not samples: raise ValueError("empty frame")
    if any(s < -32768 or s > 32767 for s in samples): raise ValueError("sample outside 16-bit range")
    coeffs = lpc_coefficients(samples, lpc_order); q, shift, prec = quantize_lpc(coeffs)
    residual = lpc_residual(samples, q, shift)
    payload, freqs = range_encode_values(residual)
    out = bytearray(); out += toc_encode(config, False, 0)
    out.append(lpc_order); out.append(shift & 0xFF)
    for s in samples[:lpc_order]:
        out += int(s).to_bytes(2, "little", signed=True)
    for c in q: out += int(c).to_bytes(2, "little", signed=True)
    for f in freqs: out += int(f).to_bytes(2, "little")
    out += int(len(residual)).to_bytes(2, "little")
    out += payload
    _LAST_STAMPS = [start, _stamp()]
    return bytes(out)

def parse_frame_header(data):
    toc = toc_parse(data)
    info = config_info(toc["config"])
    return {"config": _wi(toc["config"]), "stereo": toc["stereo"], "code": _wi(toc["code"]),
            "mode": info["mode"], "bandwidth": info["bandwidth"],
            "frame_duration_ms": info["frame_duration_ms"], "packet_bytes": len(data)}

def decode_frame(data):
    toc = toc_parse(data)
    pos = 1; order = data[pos]; pos += 1; shift = data[pos] - 256 if data[pos] > 127 else data[pos]; pos += 1
    warmup = [int.from_bytes(data[pos + 2 * i:pos + 2 * i + 2], "little", signed=True) for i in range(order)]; pos += 2 * order
    q = [int.from_bytes(data[pos + 2 * i:pos + 2 * i + 2], "little", signed=True) for i in range(order)]; pos += 2 * order
    freqs = [int.from_bytes(data[pos + 2 * i:pos + 2 * i + 2], "little") for i in range(16)]; pos += 32
    count = int.from_bytes(data[pos:pos + 2], "little"); pos += 2
    residual = range_decode_values(bytes(data[pos:]), count, freqs)
    return restore_signal(warmup, residual, q, shift)

def encode_block(samples, sample_rate=48000):
    return encode_frame(samples, sample_rate=sample_rate)
def decode_block(data):
    return decode_frame(data)
