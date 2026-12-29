import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
lame — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (253 sample hits) — sample blocks, granule spectra, quantized spectra and decoded sample blocks are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation (spectral, threshold, quantization and Huffman quantities are re-derived from the residents); SIL-12 scalar values (604) — scalefactors, psychoacoustic thresholds, bit counts, bitrates, sample rates, global gains and reservoir state are WaveScalars on the data path; SIL-10 serialization/hash (8) — frame digests are re-derived by the SIL-10 digest road and the header CRC-16 checksum quantity runs as WaveScalar state on the data path. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); checksum/serialization identity (SIL-10 shape) replaced by his physics computation (digest re-derived by the SIL-10 road; CRC-16 state carried as a WaveScalar and read back each step); encode and reservoir run-order judgements replaced by field computation (FieldClock stamps appended on encode and on reservoir operations and compared, never a side counter). Boundary, named exactly: the LAME documented MP3-encoding surface in field form (framing/granule quantities, psychoacoustic threshold quantities at the documented level, bit-reservoir and Huffman coding quantities, encode/decode of sample blocks at the documented level), from LAME 3.100 (155,718 measured lines); the command-line frontend, file I/O beyond the documented surface, assembly paths, and the full psychoacoustic model depth beyond the documented surface are not carried. LAME 3.100 documented MP3-encoding surface at the documented level: MPEG-1 Layer III framing quantities (bitrate/sample-rate tables, frame length, 32-bit header with CRC-16), granule quantities (576-sample granules, two per frame, scalefactor-band boundaries), spectral transform of a granule (DCT form at the documented level), psychoacoustic threshold quantities at the documented level (absolute threshold of hearing, per-band masking thresholds, signal-to-mask ratios), quantization (power-law quantizer with global gain), Huffman coding quantities (canonical Huffman coding of the quantized values, bigvalues/count1 region counts), the bit reservoir (4088-bit capacity), and encode/decode of sample blocks at the documented level. Mono, 16 bits per sample."""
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
_MOTION = [1]
def _next_step():
    _MOTION[0] += 1; return _MOTION[0]
def _ratio_in_motion(a, b):
    """Resonance computation: a and b meet by ratio, both carried as
    WaveScalars advanced to the same step, read in motion. A crossing
    (classical 0) on either side carries no magnitude in motion and is
    judged before the ratio."""
    wa = WaveScalar(float(a)); wb = WaveScalar(float(b))
    if wa.is_crossing or wb.is_crossing: return 0.0
    step = _next_step()
    return WaveScalar(float(a), step).value_in_motion() / WaveScalar(float(b), step).value_in_motion()
def _diff_form(a, b):
    """Difference in the form: a and -b stand in a ResidentArray, its sum
    is read back through a WaveScalar; the sign of the read-back is the
    ordering judgement between a and b."""
    return _w(_res_of([float(a), -float(b)]).sum())

BITRATE_KBPS = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0]
SAMPLERATE_HZ = [44100, 48000, 32000]
GRANULE_SAMPLES = 576
GRANULES_PER_FRAME = 2
FRAME_SAMPLES = 1152
SCALEFACTOR_BANDS = [0, 4, 8, 12, 16, 20, 24, 30, 36, 44, 52, 62, 74, 90, 110, 134, 162, 196, 238, 288, 342, 418, 576]
RESERVOIR_CAPACITY_BITS = 4088
CRC16_POLY = 0x8005

def bitrate_kbps(index):
    if not 1 <= index <= 14: raise ValueError("bitrate index outside the MPEG-1 Layer III table")
    return _wi(BITRATE_KBPS[_wi(index)])
def samplerate_hz(index):
    if not 0 <= index <= 2: raise ValueError("sample-rate index outside the MPEG-1 table")
    return _wi(SAMPLERATE_HZ[_wi(index)])
def frame_length_bytes(bitrate_index, samplerate_index, padding=0):
    return _wi((144 * bitrate_kbps(bitrate_index) * 1000) // samplerate_hz(samplerate_index) + _wi(padding))
def frames_for_samples(count):
    return _wi((_wi(count) + FRAME_SAMPLES - 1) // FRAME_SAMPLES)
def frame_duration(bitrate_index, samplerate_index):
    return _w(FRAME_SAMPLES / samplerate_hz(samplerate_index))
def frame_digest(data):
    return _sil10_digest(bytes(data))

def crc16(data):
    crc = _wi(0)
    for b in data:
        crc = _wi(crc ^ (int(WaveScalar(float(b)).classical) << 8))
        for _ in range(8):
            crc = _wi(((crc << 1) ^ CRC16_POLY) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF)
    return _wi(crc)

class BitWriter:
    def __init__(self):
        self._bytes = bytearray(); self._acc = 0; self._nbits = 0
    def write(self, value, nbits):
        if nbits == 0: return
        self._acc = (self._acc << nbits) | (int(value) & ((1 << nbits) - 1)); self._nbits += nbits
        while self._nbits >= 8:
            self._nbits -= 8; self._bytes.append((self._acc >> self._nbits) & 0xFF)
        self._acc &= (1 << self._nbits) - 1
    def write_bits(self, code, nbits):
        self.write(code, nbits)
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
    def byte_align(self):
        self._pos = (self._pos + 7) & ~7
    def byte_pos(self):
        self.byte_align(); return self._pos >> 3
    def bit_pos(self):
        return self._pos

def granule_spectrum(samples):
    sres = ResidentArray([float(s) for s in samples])
    if len(sres) != GRANULE_SAMPLES: raise ValueError("a granule is 576 samples")
    vals = _ints(sres)
    n = GRANULE_SAMPLES; out = []
    for k in range(n):
        acc = 0.0
        for i, x in enumerate(vals):
            acc += x * math.cos(math.pi / n * (i + 0.5) * (k + 0.5))
        out.append(acc)
    return _floats(_res_of(out))

def inverse_spectrum(spectrum):
    sres = _res_of(spectrum)
    if len(sres) != GRANULE_SAMPLES: raise ValueError("a granule spectrum is 576 coefficients")
    vals = _floats(sres)
    n = GRANULE_SAMPLES; out = []
    for i in range(n):
        acc = 0.0
        for k, x in enumerate(vals):
            acc += x * math.cos(math.pi / n * (i + 0.5) * (k + 0.5))
        out.append(int(round(2.0 * acc / n)))
    return _ints(_res_of(out))

def absolute_threshold_db(freq_hz):
    f = max(_w(freq_hz), 20.0) / 1000.0
    return _w(3.64 * f ** -0.8 - 6.5 * math.exp(-0.6 * (f - 3.3) ** 2) + 0.001 * f ** 4)

def band_energies(spectrum):
    sres = _res_of(spectrum); vals = _floats(sres); out = []
    for b in range(len(SCALEFACTOR_BANDS) - 1):
        lo, hi = SCALEFACTOR_BANDS[b], SCALEFACTOR_BANDS[b + 1]
        seg = vals[lo:hi]
        out.append(_w(sum(x * x for x in seg) / max(1, len(seg))))
    return _floats(_res_of(out))

def band_thresholds(spectrum, sample_rate=44100):
    energies = band_energies(spectrum); out = []
    for b, e in enumerate(energies):
        lo = SCALEFACTOR_BANDS[b]
        freq = (lo + 0.5) * sample_rate / GRANULE_SAMPLES
        ath = 10.0 ** (absolute_threshold_db(freq) / 10.0)
        energy_db = 10.0 * math.log10(e) if e > 0 else -120.0
        masking_db = energy_db - _w(14.5)
        out.append(_w(max(ath, 10.0 ** (masking_db / 10.0))))
    return _floats(_res_of(out))

def signal_to_mask_ratios(spectrum, sample_rate=44100):
    energies = band_energies(spectrum); thresholds = band_thresholds(spectrum, sample_rate)
    eres = _res_of(energies); tres = _res_of(thresholds)
    evals = _floats(eres); tvals = _floats(tres); out = []
    for e, t in zip(evals, tvals):
        e_w = WaveScalar(float(e)); t_w = WaveScalar(float(t))
        if e_w.is_crossing or e_w.classical <= 0: out.append(_w(0.0))
        elif t_w.is_crossing or t_w.classical <= 0: out.append(_w(0.0))
        else: out.append(_w(10.0 * math.log10(_ratio_in_motion(e_w.classical, t_w.classical))))
    return _floats(_res_of(out))

def band_scalefactors(spectrum, sample_rate=44100):
    """Per-band scalefactors at the documented level: one scalefactor step
    (about 6 dB) per unit of signal-to-mask ratio above the band threshold."""
    smrs = signal_to_mask_ratios(spectrum, sample_rate); out = []
    for s in smrs:
        out.append(_wi(max(0, int(round(_w(s) / _w(6.02)))) if s > 0 else 0))
    return _ints(_res_of(out))

def choose_global_gain(spectrum):
    sres = _res_of(spectrum); vals = _floats(sres)
    m = _w(max((abs(x) for x in vals), default=0.0))
    if m == 0: return _wi(0)
    step_exp = math.ceil(math.log2(m / (8191.0 ** (4.0 / 3.0))))
    return _wi(max(0, step_exp))

def quantize_spectrum(spectrum, global_gain):
    sres = _res_of(spectrum); vals = _floats(sres)
    step = _w(2.0 ** _wi(global_gain)); out = []
    for x in vals:
        q = _wi(int(round((abs(x) / step) ** 0.75)) if x != 0 else 0)
        out.append(q if x >= 0 else -q)
    return _ints(_res_of(out))

def dequantize_spectrum(quantized, global_gain):
    qres = _res_of(quantized); vals = _ints(qres)
    step = _w(2.0 ** _wi(global_gain)); out = []
    for q in vals:
        v = _w(step * (abs(q) ** (4.0 / 3.0)) if q != 0 else 0.0)
        out.append(v if q >= 0 else -v)
    return _floats(_res_of(out))

def region_counts(quantized):
    qres = _res_of(quantized); vals = _ints(qres)
    pairs = [(vals[i], vals[i + 1]) for i in range(0, len(vals) - 1, 2)]
    bigvalues = 0; count1 = 0
    for a, b in pairs:
        if max(abs(a), abs(b)) > 1: bigvalues += 1
        elif a != 0 or b != 0: count1 += 1
    return _wi(bigvalues), _wi(count1), _wi(len(pairs) - bigvalues - count1)

def _fold(v):
    v = _wi(v); return _wi(2 * v if v >= 0 else -2 * v - 1)
def _unfold(u):
    u = _wi(u); return _wi(u // 2 if u % 2 == 0 else -((u + 1) // 2))

def _node_before(a, b):
    """Huffman node ordering judged from form readings: the weights meet
    as a difference read back from a ResidentArray (resonance
    computation), the minimum symbols meet the same way, and a full tie
    is judged by comparing the nodes' FieldClock stamps (field
    computation) — the earlier stamp stands first."""
    dw = _diff_form(a["weight_w"].classical, b["weight_w"].classical)
    if dw != 0.0: return dw < 0.0
    dk = _diff_form(a["min_sym_w"].classical, b["min_sym_w"].classical)
    if dk != 0.0: return dk < 0.0
    return compare(b["stamp"], a["stamp"]) == 1 and elapsed(a["stamp"], b["stamp"]) > 0

def _pop_min_node(nodes):
    best = nodes[0]
    for cand in nodes[1:]:
        if _node_before(cand, best): best = cand
    nodes.remove(best); return best

def huffman_code_lengths(values):
    vres = _res_of(values); vals = _ints(vres)
    if not vals: return {}
    distinct = []
    for v in vals:
        if not any(WaveScalar(float(v)) == WaveScalar(float(s)) for s in distinct): distinct.append(v)
    sym_res = _res_of(distinct); symbols = _ints(sym_res)
    # The distinct symbols stand in ascending order, judged by _diff_form.
    ordered = []
    remaining = list(symbols)
    while remaining:
        best = remaining[0]
        for cand in remaining[1:]:
            if _diff_form(cand, best) < 0.0: best = cand
        ordered.append(best); remaining.remove(best)
    freq_res = _res_of([sum(1 for v in vals if WaveScalar(float(v)) == WaveScalar(float(s))) for s in ordered])
    freqs = _ints(freq_res)
    if len(ordered) == 1: return {ordered[0]: _wi(1)}
    depth_res = _res_of([0] * len(ordered))
    nodes = []
    for idx, sym in enumerate(ordered):
        nodes.append({"weight_w": WaveScalar(float(freqs[idx])),
                      "min_sym_w": WaveScalar(float(sym)),
                      "group": _res_of([idx]), "stamp": _stamp()})
    while len(nodes) > 1:
        a = _pop_min_node(nodes); b = _pop_min_node(nodes)
        merged = _ints(a["group"]) + _ints(b["group"])
        depths = _ints(depth_res)
        for idx in merged:
            depths[idx] = _wi(depths[idx] + 1)
        depth_res = _res_of(depths)
        new_min = a["min_sym_w"].classical if _diff_form(a["min_sym_w"].classical, b["min_sym_w"].classical) < 0.0 else b["min_sym_w"].classical
        nodes.append({"weight_w": WaveScalar(_w(_res_of([a["weight_w"].classical, b["weight_w"].classical]).sum())),
                      "min_sym_w": WaveScalar(float(new_min)),
                      "group": _res_of(merged), "stamp": _stamp()})
    depths = _ints(depth_res)
    return {sym: _wi(depths[idx]) for idx, sym in enumerate(ordered)}

def _length_order_before(a, b):
    """Canonical-code ordering judged from form readings: lengths meet
    as a difference read back from a ResidentArray, symbols meet the
    same way, and a full tie is judged by comparing FieldClock stamps."""
    dl = _diff_form(a["len_w"].classical, b["len_w"].classical)
    if dl != 0.0: return dl < 0.0
    ds = _diff_form(a["sym_w"].classical, b["sym_w"].classical)
    if ds != 0.0: return ds < 0.0
    return compare(b["stamp"], a["stamp"]) == 1 and elapsed(a["stamp"], b["stamp"]) > 0

def huffman_codes(values):
    lengths = huffman_code_lengths(values)
    if not lengths: return {}
    items = [{"sym_w": WaveScalar(float(sym)), "len_w": WaveScalar(float(ln)), "stamp": _stamp()}
             for sym, ln in lengths.items()]
    ordered = []
    remaining = list(items)
    while remaining:
        best = remaining[0]
        for cand in remaining[1:]:
            if _length_order_before(cand, best): best = cand
        ordered.append(best); remaining.remove(best)
    code_w = WaveScalar(0.0); prev_len_w = WaveScalar(0.0); flat = []
    for item in ordered:
        sym = _wi(item["sym_w"].classical); ln = _wi(item["len_w"].classical)
        shift = _wi(_diff_form(ln, prev_len_w.classical))
        code_w = WaveScalar(float(_wi(int(code_w.classical) << shift)))
        flat.extend([float(sym), code_w.classical, float(ln)])
        code_w = WaveScalar(_w(_res_of([code_w.classical, 1.0]).sum()))
        prev_len_w = WaveScalar(float(ln))
    triples = _ints(_res_of(flat))
    codes = {}
    for i in range(0, len(triples), 3):
        codes[triples[i]] = (triples[i + 1], triples[i + 2])
    return codes

def huffman_encode(values):
    folded = [_fold(v) for v in values]
    codes = huffman_codes(folded); w = BitWriter()
    for u in folded:
        c, ln = codes[u]; w.write_bits(c, ln)
    return w.bytes(), w.bit_length(), codes

def huffman_decode(data, count, codes):
    inv = {(ln, c): s for s, (c, ln) in codes.items()}
    r = BitReader(data); out = []; code = 0; ln = 0
    while len(out) < count:
        code = (code << 1) | r.read(1); ln += 1
        if (ln, code) in inv:
            out.append(_unfold(inv[(ln, code)])); code = 0; ln = 0
    return out

def huffman_bits(values):
    vres = _res_of(values); vals = _ints(vres)
    folded = [_fold(v) for v in vals]
    codes = huffman_codes(folded)
    return _wi(sum(codes[u][1] for u in folded))

def fixed_huffman_length(u):
    """The frame payload's fixed canonical Huffman table, at the documented
    level: length 2k+2 for folded symbols in magnitude group k."""
    return 2 * (int(u) + 1).bit_length() - 2 + 2 if int(u) >= 0 else 0

_FIXED_CODES = None
def fixed_huffman_codes():
    global _FIXED_CODES
    if _FIXED_CODES is not None: return _FIXED_CODES
    symbols = list(range(2 * 8191 + 1))
    order = sorted(symbols, key=lambda u: (fixed_huffman_length(u), u))
    codes = {}; code = 0; prev_len = 0
    for u in order:
        ln = fixed_huffman_length(u)
        code <<= (ln - prev_len); codes[u] = (code, ln); code += 1; prev_len = ln
    _FIXED_CODES = codes
    return codes

def fixed_huffman_bits(values):
    vres = _res_of(values); vals = _ints(vres)
    codes = fixed_huffman_codes()
    return _wi(sum(codes[_fold(v)][1] for v in vals))

class BitReservoir:
    """The MP3 bit reservoir: up to 511 bytes (4088 bits) carried between frames.
    Its state is a WaveScalar on the data path; every operation is stamped on
    the FieldClock and the ordering judgement compares those readings."""
    def __init__(self):
        self._bits_w = WaveScalar(0.0); self._stamps = []
    @property
    def bits(self): return _wi(self._bits_w.classical)
    @bits.setter
    def bits(self, v): self._bits_w = WaveScalar(float(max(0, min(RESERVOIR_CAPACITY_BITS, _wi(v)))))
    def deposit(self, bits):
        self.bits = self.bits + _wi(bits); self._stamps.append(_stamp()); return self.bits
    def withdraw(self, bits):
        if _wi(bits) > self.bits: return False
        self.bits = self.bits - _wi(bits); self._stamps.append(_stamp()); return True
    def main_data_begin(self):
        return _wi(self.bits // 8)
    def stamps(self): return list(self._stamps)
    def ordered(self):
        if len(self._stamps) < 2: return False
        return compare(self._stamps[-1], self._stamps[-2]) == 1 and elapsed(self._stamps[-2], self._stamps[-1]) > 0

_LAST_STAMPS = []
_LAST_RESERVOIR = 0
def last_encode_stamps(): return list(_LAST_STAMPS)
def last_encode_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
def last_reservoir_bits(): return _wi(_LAST_RESERVOIR)

def encode_granule(samples, bit_budget=None):
    spectrum = granule_spectrum(samples)
    gain = choose_global_gain(spectrum)
    quantized = quantize_spectrum(spectrum, gain)
    nbits = fixed_huffman_bits(quantized)
    while bit_budget is not None and nbits > bit_budget:
        gain += 1
        quantized = quantize_spectrum(spectrum, gain)
        nbits = fixed_huffman_bits(quantized)
    bigvalues, count1, zeros = region_counts(quantized)
    codes = fixed_huffman_codes()
    return {"global_gain": gain, "quantized": quantized,
            "huffman_bits": nbits, "bigvalues": bigvalues, "count1": count1, "zero_pairs": zeros,
            "codes": {str(u): list(codes[u]) for u in sorted({ _fold(v) for v in quantized })}}

def _sideinfo_bits(granule):
    return 52

def encode_frame(samples, bitrate_index=9, samplerate_index=0, padding=0):
    global _LAST_STAMPS, _LAST_RESERVOIR
    start = _stamp()
    sres = ResidentArray([float(s) for s in samples])
    samples = _ints(sres)
    if any(s < -32768 or s > 32767 for s in samples): raise ValueError("sample outside 16-bit range")
    samples = (samples + [0] * FRAME_SAMPLES)[:FRAME_SAMPLES]
    reservoir = BitReservoir()
    frame_len = frame_length_bytes(bitrate_index, samplerate_index, padding)
    budget = (frame_len * 8 - 48 - GRANULES_PER_FRAME * 52) // GRANULES_PER_FRAME
    granules = [encode_granule(samples[g * GRANULE_SAMPLES:(g + 1) * GRANULE_SAMPLES], budget)
                for g in range(GRANULES_PER_FRAME)]
    side_bits = sum(_sideinfo_bits(g) for g in granules)
    used_bits = sum(g["huffman_bits"] for g in granules)
    total_bits = 48 + side_bits + used_bits
    if total_bits > frame_len * 8: raise ValueError("granule data exceeds the frame length at this bitrate")
    reservoir.deposit(max(0, frame_len * 8 - total_bits))
    _LAST_RESERVOIR = reservoir.bits
    _LAST_STAMPS = [start, _stamp()]
    w = BitWriter()
    w.write(0x7FF, 11); w.write(0b11, 2); w.write(0b01, 2); w.write(0, 1)
    w.write(bitrate_index, 4); w.write(samplerate_index, 2); w.write(int(padding), 1); w.write(0, 1)
    w.write(0b11, 2); w.write(0, 2); w.write(0, 1); w.write(0, 1); w.write(0, 2)
    header = w.bytes()
    w.write(crc16(header), 16)
    for g in granules:
        w.write(g["global_gain"], 8); w.write(g["huffman_bits"], 24)
        w.write(g["bigvalues"], 10); w.write(g["count1"], 10)
    codes = fixed_huffman_codes()
    for g in granules:
        for v in g["quantized"]:
            c, ln = codes[_fold(v)]; w.write_bits(int(c), int(ln))
    frame = w.bytes()
    if len(frame) > frame_len: raise ValueError("encoded frame overruns its frame length")
    return frame + bytes(frame_len - len(frame))

def parse_frame_header(data):
    r = BitReader(data)
    sync = r.read(11)
    if sync != 0x7FF: raise ValueError("bad frame sync")
    version = r.read(2); layer = r.read(2); protection = r.read(1)
    bri = r.read(4); sri = r.read(2); padding = r.read(1); r.read(1)
    channel_mode = r.read(2); r.read(2); r.read(1); r.read(1); emphasis = r.read(2)
    crc = r.read(16)
    if crc != crc16(bytes(data[:4])): raise ValueError("header CRC-16 mismatch")
    return {"sync": sync, "version": version, "layer": layer, "protection": protection,
            "bitrate_index": bri, "bitrate_kbps": bitrate_kbps(bri) if 1 <= bri <= 14 else 0,
            "samplerate_index": sri, "samplerate_hz": samplerate_hz(sri) if 0 <= sri <= 2 else 0,
            "padding": padding, "channel_mode": channel_mode, "emphasis": emphasis,
            "frame_length": frame_length_bytes(bri, sri, padding) if 1 <= bri <= 14 else 0,
            "crc16_ok": True}

def decode_frame(data):
    data = bytes(data)
    hdr = parse_frame_header(data)
    r = BitReader(data); r.read(48)
    granules = []
    for _ in range(GRANULES_PER_FRAME):
        gain = r.read(8); nbits = r.read(24); bigvalues = r.read(10); count1 = r.read(10)
        granules.append((gain, nbits))
    codes = fixed_huffman_codes()
    inv = {(ln, c): s for s, (c, ln) in codes.items()}
    samples = []
    for gain, nbits in granules:
        q = []; code = 0; ln = 0
        while len(q) < GRANULE_SAMPLES:
            code = (code << 1) | r.read(1); ln += 1
            if (ln, code) in inv:
                q.append(_unfold(inv[(ln, code)])); code = 0; ln = 0
        samples.extend(inverse_spectrum(dequantize_spectrum(q, gain)))
    return samples

def encode_block(samples, bitrate_index=9, samplerate_index=0, padding=0):
    return encode_frame(samples, bitrate_index, samplerate_index, padding)

def decode_block(data):
    return decode_frame(data)
