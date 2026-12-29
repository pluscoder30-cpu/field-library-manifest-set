import math
import flacfield as F

SINE = [int(12000 * math.sin(2 * math.pi * 3 * t / 64)) for t in range(64)]
RAMP = [(t * 37) % 2000 - 1000 for t in range(48)]
CONST = [500] * 32
NOISE = [((t * 1103515245 + 12345) >> 8) % 4000 - 2000 for t in range(40)]

def test_crc8_known_vector():
    # CRC-8 (poly 0x07) of "123456789" is 0xF4
    assert F.crc8(b"123456789") == 0xF4
def test_crc16_known_vector():
    # CRC-16/BUYPASS (poly 0x8005) of "123456789" is 0xFEE8
    assert F.crc16(b"123456789") == 0xFEE8
def test_crc_empty():
    assert F.crc8(b"") == 0 and F.crc16(b"") == 0
def test_frame_digest_stable():
    d = F.frame_digest(b"flac")
    assert len(d) == 64 and d == F.frame_digest(b"flac") and d != F.frame_digest(b"flad")
def test_rice_roundtrip():
    vals = [0, 1, -1, 5, -5, 100, -100, 0, 7]
    data, p = F.rice_encode(vals)
    assert F.rice_decode(data, len(vals), p) == vals
def test_rice_param_choice():
    vals = [1000, -1000, 999, -999] * 4
    p = F.choose_rice_param(vals)
    assert F.rice_bits(vals, p) <= F.rice_bits(vals, 0)
def test_rice_bits_positive():
    assert F.rice_bits([0], 0) == 1 and F.rice_bits([3], 2) > 0
def test_fixed_residual_orders():
    assert F.fixed_residual(CONST, 0) == CONST
    assert F.fixed_residual(CONST, 1) == [0] * 31
    assert F.fixed_residual(RAMP, 1)[:5] == [37] * 5
def test_best_fixed_order_constant():
    assert F.best_fixed_order(CONST) >= 1
def test_lpc_coefficients_sine():
    coeffs = F.lpc_coefficients(SINE, 2)
    assert len(coeffs) == 2 and abs(coeffs[0]) > 0.5
def test_quantize_lpc_range():
    q, shift, prec = F.quantize_lpc([0.9, -0.5, 0.25])
    assert prec == 15 and all(-16384 <= c <= 16383 for c in q) and len(q) == 3
def test_lpc_residual_restore():
    q, shift, _ = F.quantize_lpc(F.lpc_coefficients(SINE, 4))
    res = F.lpc_residual(SINE, q, shift)
    assert len(res) == len(SINE) - 4
    restored = F._restore_lpc(SINE[:4], res, q, shift)
    assert restored == SINE
def test_streaminfo_roundtrip():
    si = F.StreamInfo(16, 4096, 44100, 1, 16, 12345)
    back = F.StreamInfo.from_bytes(si.to_bytes())
    assert (back.min_blocksize, back.max_blocksize, back.sample_rate, back.channels,
            back.bits_per_sample, back.total_samples) == (16, 4096, 44100, 1, 16, 12345)
    assert len(si.to_bytes()) == 34
def test_streaminfo_frame_duration():
    si = F.StreamInfo(sample_rate=44100)
    assert abs(si.frame_duration(4410) - 0.1) < 1e-12
def test_encode_decode_sine():
    frame = F.encode_frame(SINE)
    assert F.decode_frame(frame) == SINE
def test_encode_decode_ramp():
    assert F.decode_frame(F.encode_frame(RAMP)) == RAMP
def test_encode_decode_constant():
    assert F.decode_frame(F.encode_frame(CONST)) == CONST
def test_encode_decode_noise():
    assert F.decode_frame(F.encode_frame(NOISE)) == NOISE
def test_encode_decode_single_and_edges():
    assert F.decode_frame(F.encode_frame([0])) == [0]
    assert F.decode_frame(F.encode_frame([-32768, 32767, 0, -1, 1])) == [-32768, 32767, 0, -1, 1]
def test_frame_header_parse():
    frame = F.encode_frame(SINE, frame_number=7)
    hdr = F.parse_frame_header(frame)
    assert hdr["sync"] == 0x3FFE and hdr["blocksize"] == 64 and hdr["channels"] == 1
    assert hdr["bits_per_sample"] == 16 and hdr["frame_number"] == 7 and hdr["crc8_ok"] is True
def test_frame_crc16_detects_corruption():
    frame = bytearray(F.encode_frame(RAMP)); frame[len(frame) // 2] ^= 0xFF
    try: F.decode_frame(bytes(frame)); assert False
    except ValueError: pass
def test_encode_rejects_out_of_range():
    try: F.encode_frame([40000]); assert False
    except ValueError: pass
def test_encode_stamps_ordered():
    F.encode_frame(SINE)
    assert F.last_encode_ordered() is True and len(F.last_encode_stamps()) == 2
def test_block_aliases():
    assert F.decode_block(F.encode_block(RAMP)) == RAMP
