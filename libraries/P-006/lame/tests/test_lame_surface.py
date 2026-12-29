import math
import lamefield as L

SINE = [int(12000 * math.sin(2 * math.pi * 3 * t / 64)) for t in range(1152)]
RAMP = [(t * 37) % 2000 - 1000 for t in range(1152)]
CONST = [500] * 1152
NOISE = [((t * 1103515245 + 12345) >> 8) % 4000 - 2000 for t in range(1152)]

def _snr_db(sig, dec):
    err = [a - b for a, b in zip(sig, dec)]
    s = sum(x * x for x in sig) / len(sig); n = sum(e * e for e in err) / len(err)
    return 10 * math.log10(s / n) if n else 99.0

def test_bitrate_table():
    assert L.bitrate_kbps(1) == 32 and L.bitrate_kbps(9) == 128 and L.bitrate_kbps(14) == 320
    try: L.bitrate_kbps(15); assert False
    except ValueError: pass
def test_samplerate_table():
    assert L.samplerate_hz(0) == 44100 and L.samplerate_hz(1) == 48000 and L.samplerate_hz(2) == 32000
def test_frame_length():
    # 144 * 128000 / 44100 = 417 (integer), 320 kbps -> 1044, padding adds a byte
    assert L.frame_length_bytes(9, 0) == 417 and L.frame_length_bytes(14, 0) == 1044
    assert L.frame_length_bytes(9, 0, 1) == 418
def test_frames_for_samples():
    assert L.frames_for_samples(0) == 0 and L.frames_for_samples(1152) == 1 and L.frames_for_samples(1153) == 2
def test_frame_duration():
    assert abs(L.frame_duration(9, 0) - 1152 / 44100) < 1e-12
def test_crc16_known_vector():
    # CRC-16/BUYPASS (poly 0x8005) of "123456789" is 0xFEE8
    assert L.crc16(b"123456789") == 0xFEE8 and L.crc16(b"") == 0
def test_frame_digest_stable():
    d = L.frame_digest(b"lame")
    assert len(d) == 64 and d == L.frame_digest(b"lame") and d != L.frame_digest(b"lamf")
def test_spectrum_inverse_roundtrip():
    g = SINE[:576]
    assert L.inverse_spectrum(L.granule_spectrum(g)) == g
def test_spectrum_constant_peak():
    sp = L.granule_spectrum([500] * 576)
    assert abs(sp[0]) > 100000 and len(sp) == 576
def test_granule_length_checked():
    try: L.granule_spectrum([1, 2, 3]); assert False
    except ValueError: pass
def test_absolute_threshold():
    assert abs(L.absolute_threshold_db(1000) - 3.369) < 0.01
    assert L.absolute_threshold_db(4000) < L.absolute_threshold_db(1000)
def test_band_thresholds_and_scalefactors():
    sp = L.granule_spectrum(SINE[:576])
    th = L.band_thresholds(sp); sf = L.band_scalefactors(sp)
    assert len(th) == 22 and len(sf) == 22 and all(t > 0 for t in th) and all(s >= 0 for s in sf)
    assert len(L.band_energies(sp)) == 22 and len(L.SCALEFACTOR_BANDS) == 23
def test_signal_to_mask_ratios():
    sp = L.granule_spectrum(SINE[:576])
    smr = L.signal_to_mask_ratios(sp)
    assert len(smr) == 22 and max(smr) <= 14.5 + 1e-9
def test_quantize_roundtrip_close():
    sp = L.granule_spectrum(SINE[:576]); gain = L.choose_global_gain(sp)
    q = L.quantize_spectrum(sp, gain)
    assert max(abs(v) for v in q) <= 8191
    back = L.dequantize_spectrum(q, gain)
    assert max(abs(a - b) for a, b in zip(sp, back)) < 0.05 * max(abs(x) for x in sp)
    assert L.quantize_spectrum([0.0] * 576, gain) == [0] * 576
def test_region_counts():
    assert L.region_counts([0, 0, 1, 0, 5, 2, 0, 1]) == (1, 2, 1)
    assert L.region_counts([0] * 576) == (0, 0, 288)
def test_huffman_adaptive_roundtrip():
    vals = [0, 1, -1, 5, -5, 100, -100, 0, 7]
    data, nbits, codes = L.huffman_encode(vals)
    assert L.huffman_decode(data, len(vals), codes) == vals
    assert L.huffman_bits(vals) == nbits
def test_huffman_code_lengths_valid():
    lengths = L.huffman_code_lengths([0, 0, 0, 1, 1, 2])
    assert lengths[0] <= lengths[2] and sum(2.0 ** -ln for ln in lengths.values()) <= 1.0 + 1e-12
def test_fixed_huffman_bits():
    assert L.fixed_huffman_bits([0] * 576) > 0
    assert L.fixed_huffman_bits([100] * 10) > L.fixed_huffman_bits([0] * 10)
def test_reservoir_operations():
    r = L.BitReservoir()
    assert r.deposit(100) == 100 and r.withdraw(40) is True and r.bits == 60
    assert r.main_data_begin() == 7 and r.withdraw(1000) is False
    r.deposit(10000); assert r.bits == L.RESERVOIR_CAPACITY_BITS == 4088
    assert len(r.stamps()) >= 2 and r.ordered() is True
def test_encode_decode_sine_snr():
    dec = L.decode_frame(L.encode_frame(SINE))
    assert len(dec) == 1152 and _snr_db(SINE, dec) > 10.0
def test_encode_decode_ramp_and_constant_snr():
    assert _snr_db(RAMP, L.decode_frame(L.encode_frame(RAMP))) > 10.0
    assert _snr_db(CONST, L.decode_frame(L.encode_frame(CONST))) > 10.0
def test_encode_decode_noise_snr():
    assert _snr_db(NOISE, L.decode_frame(L.encode_frame(NOISE))) > 10.0
def test_encode_frame_length_exact():
    assert len(L.encode_frame(SINE)) == L.frame_length_bytes(9, 0)
    assert len(L.encode_frame(SINE, bitrate_index=14)) == 1044
def test_frame_header_parse():
    hdr = L.parse_frame_header(L.encode_frame(SINE))
    assert hdr["sync"] == 0x7FF and hdr["version"] == 3 and hdr["layer"] == 1
    assert hdr["bitrate_kbps"] == 128 and hdr["samplerate_hz"] == 44100
    assert hdr["frame_length"] == 417 and hdr["crc16_ok"] is True
def test_header_crc_detects_corruption():
    frame = bytearray(L.encode_frame(RAMP)); frame[1] ^= 0xFF
    try: L.parse_frame_header(bytes(frame)); assert False
    except ValueError: pass
def test_encode_rejects_out_of_range():
    try: L.encode_frame([40000] * 10); assert False
    except ValueError: pass
def test_encode_stamps_and_reservoir():
    L.encode_frame(SINE)
    assert L.last_encode_ordered() is True and len(L.last_encode_stamps()) == 2
    assert 0 <= L.last_reservoir_bits() <= 4088
def test_block_aliases():
    frame = L.encode_block(RAMP)
    assert len(frame) == 417 and _snr_db(RAMP, L.decode_block(frame)) > 10.0
