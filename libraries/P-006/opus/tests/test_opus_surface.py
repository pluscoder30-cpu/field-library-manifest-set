import math
import opusfield as O

FRAME = [int(9000 * math.sin(2 * math.pi * 3 * t / 64)) for t in range(960)]
SMALL = [int(5000 * math.sin(2 * math.pi * t / 32)) for t in range(192)]
RAMP = [(t * 37) % 2000 - 1000 for t in range(480)]
CONST = [400] * 480

def test_config_table():
    assert len(O.CONFIGS) == 32
    assert O.config_info(0)["mode"] == "SILK" and O.config_info(31)["mode"] == "CELT"
    assert O.config_info(31)["bandwidth"] == "FB" and O.config_info(31)["frame_duration_ms"] == 20.0
    assert O.config_info(16)["mode"] == "CELT" and O.config_info(12)["mode"] == "Hybrid"
    try: O.config_info(32); assert False
    except ValueError: pass
def test_samples_per_frame():
    assert O.samples_per_frame(48000, 20.0) == 960 and O.samples_per_frame(8000, 10.0) == 80
    assert O.samples_per_frame(48000, 2.5) == 120 and O.samples_per_frame(16000, 60.0) == 960
    assert abs(O.frame_duration_ms(48000, 960) - 20.0) < 1e-12
def test_toc_roundtrip():
    for cfg in (0, 15, 31):
        toc = O.toc_parse(O.toc_encode(cfg, stereo=True, code=2))
        assert toc == {"config": cfg, "stereo": True, "code": 2}
def test_split_packet_codes():
    assert O.split_packet(O.toc_encode(31, code=0) + b"abc") == [b"abc"]
    assert O.split_packet(O.toc_encode(31, code=1) + b"abcd") == [b"ab", b"cd"]
    pkt = O.toc_encode(31, code=2) + bytes([3]) + b"xyz" + b"rest"
    assert O.split_packet(pkt) == [b"xyz", b"rest"]
    pkt3 = bytes([31 << 3 | 3]) + bytes([2]) + bytes([2]) + b"ab" + b"cdef"
    assert O.split_packet(pkt3) == [b"ab", b"cdef"]
def test_split_packet_long_length():
    f1 = bytes(range(256)) * 2  # 512 bytes, length code >=252
    pkt = O.toc_encode(31, code=2) + bytes([252 + (512 - 252) % 4, (512 - 252) // 4]) + f1 + b"tail"
    assert O.split_packet(pkt) == [f1, b"tail"]
def test_frame_digest_stable():
    d = O.frame_digest(b"opus")
    assert len(d) == 64 and d == O.frame_digest(b"opus") and d != O.frame_digest(b"oput")
def test_range_coder_roundtrip():
    vals = [0, 1, -1, 100, -100, 3000, -3000, 0, 42]
    data, freqs = O.range_encode_values(vals)
    assert O.range_decode_values(data, len(vals), freqs) == vals
    assert O.range_bits(vals) == len(data) * 8
def test_range_coder_interval_state():
    enc = O.RangeEncoder([10] * 16); lo0, rng0 = enc.interval()
    assert lo0 == 0 and rng0 == 2**32
    enc.encode_symbol(3); lo1, rng1 = enc.interval()
    assert rng1 > 0 and lo1 >= 0
def test_spectrum_inverse_roundtrip():
    assert O.inverse_spectrum(O.celt_spectrum(SMALL)) == SMALL
def test_band_energies_and_gains():
    sp = O.celt_spectrum(FRAME)
    e = O.band_energies(sp); g = O.band_gains_db(sp)
    assert len(e) == len(O.CELT_BANDS) - 1 == 21 and len(g) == 21 and all(x >= 0 for x in e)
def test_apply_gain_and_energy():
    assert O.apply_gain([1000, -1000], 0.0) == [1000, -1000]
    assert O.apply_gain([1000], 6.0206) == [2000] or abs(O.apply_gain([1000], 6.0206)[0] - 2000) <= 1
    assert abs(O.frame_energy(CONST) - 400.0) < 1e-9
def test_lpc_residual_restore():
    coeffs = O.lpc_coefficients(FRAME, 8); q, shift, prec = O.quantize_lpc(coeffs)
    assert len(q) == 8 and prec == 15
    res = O.lpc_residual(FRAME, q, shift)
    assert O.restore_signal(FRAME[:8], res, q, shift) == FRAME
def test_encode_decode_exact_sine():
    assert O.decode_frame(O.encode_frame(FRAME)) == FRAME
def test_encode_decode_exact_ramp_const():
    assert O.decode_frame(O.encode_frame(RAMP)) == RAMP
    assert O.decode_frame(O.encode_frame(CONST)) == CONST
def test_encode_decode_small_order():
    assert O.decode_frame(O.encode_frame(SMALL, lpc_order=4)) == SMALL
def test_frame_header_parse():
    hdr = O.parse_frame_header(O.encode_frame(FRAME))
    assert hdr["config"] == 31 and hdr["mode"] == "CELT" and hdr["bandwidth"] == "FB"
    assert hdr["frame_duration_ms"] == 20.0 and hdr["code"] == 0
def test_bitrate_for():
    pkt = O.encode_frame(FRAME)
    assert O.bitrate_for(960, 48000, len(pkt)) == round(len(pkt) * 8 / 0.02)
def test_encode_rejects():
    try: O.encode_frame([]); assert False
    except ValueError: pass
    try: O.encode_frame([40000] * 10); assert False
    except ValueError: pass
def test_encode_stamps_ordered():
    O.encode_frame(FRAME)
    assert O.last_encode_ordered() is True and len(O.last_encode_stamps()) == 2
def test_block_aliases():
    assert O.decode_block(O.encode_block(RAMP)) == RAMP
