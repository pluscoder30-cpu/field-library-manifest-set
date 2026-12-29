import math
import jpegfield as F

GRAD = [(x * 3 + y * 7) % 256 for y in range(8) for x in range(8)]
CONST128 = [128] * 64
CONST255 = [255] * 64
CHECK = [255 if (x + y) % 2 else 0 for y in range(8) for x in range(8)]

def test_quant_table_quality_50_is_base():
    assert F.lum_quant_table(50) == F.STD_LUM_Q
    assert F.chr_quant_table(50) == F.STD_CHR_Q
def test_quant_table_quality_100_all_ones():
    assert F.lum_quant_table(100) == [1] * 64
def test_quality_scale_values():
    assert F.quality_scale(50) == 100 and F.quality_scale(90) == 20 and F.quality_scale(25) == 200
    assert F.quality_scale(0) == F.quality_scale(1) and F.quality_scale(200) == F.quality_scale(100)
def test_quant_table_quality_90_first_values():
    assert F.lum_quant_table(90)[:4] == [3, 2, 2, 3]
def test_quant_table_clamped_baseline():
    assert max(F.lum_quant_table(1)) <= 255 and min(F.lum_quant_table(1)) >= 1
def test_rgb_to_ycbcr_red():
    y, cb, cr = F.rgb_pixel_to_ycbcr(255, 0, 0)
    assert (y, cb, cr) == (76, 85, 255)
def test_rgb_to_ycbcr_grey():
    y, cb, cr = F.rgb_pixel_to_ycbcr(128, 128, 128)
    assert y == 128 and cb == 128 and cr == 128
def test_colour_roundtrip():
    for px in [(255, 0, 0), (0, 255, 0), (0, 0, 255), (12, 34, 56), (200, 180, 160)]:
        back = F.ycbcr_pixel_to_rgb(*F.rgb_pixel_to_ycbcr(*px))
        assert all(abs(a - b) <= 1 for a, b in zip(back, px))
def test_forward_dct_constant_128_all_zero():
    assert all(abs(v) < 1e-9 for v in F.forward_dct(CONST128))
def test_forward_dct_constant_255_dc():
    coeffs = F.forward_dct(CONST255)
    assert abs(coeffs[0] - 1016.0) < 1e-6 and all(abs(v) < 1e-6 for v in coeffs[1:])
def test_dct_idct_roundtrip():
    back = F.inverse_dct(F.forward_dct(GRAD))
    assert all(abs(a - b) < 1e-6 for a, b in zip(back, GRAD))
def test_quantize_dequantize_exact_multiples():
    coeffs = [float(q * 3) for q in F.STD_LUM_Q]
    q = F.quantize_block(coeffs, F.STD_LUM_Q)
    assert q == [3] * 64 and F.dequantize_block(q, F.STD_LUM_Q) == coeffs
def test_quantize_rounding():
    qt = [10] * 64
    assert F.quantize_block([14.0, 15.0, -15.0, -14.0] + [0.0] * 60, qt)[:4] == [1, 2, -2, -1]
def test_zigzag_roundtrip_and_head():
    assert F.unzigzag_order(F.zigzag_order(GRAD)) == GRAD
    assert F.zigzag_order(list(range(64)))[:6] == [0, 1, 8, 16, 9, 2]
def test_dc_category():
    assert [F.dc_category(v) for v in (0, 1, -1, 3, -4, 255, -256)] == [0, 1, 1, 2, 3, 8, 9]
def test_huffman_tables_complete():
    assert len(F.TABLES["ac_lum"][0]) == len(F.AC_LUM_VALS) == 162
    assert len(F.TABLES["ac_chr"][0]) == len(F.AC_CHR_VALS)
    assert len(F.TABLES["dc_lum"][0]) == 12
def test_huffman_roundtrip_sparse():
    zz = [100, 0, 0, 5] + [0] * 60
    data, dc = F.huffman_encode_block(zz)
    back, dc2 = F.huffman_decode_block(data)
    assert back == zz and dc == dc2 == 100
def test_huffman_roundtrip_runs_and_zrl():
    zz = [0] * 64; zz[0] = -37; zz[40] = 12; zz[63] = -1
    data, _ = F.huffman_encode_block(zz, chroma=True)
    back, _ = F.huffman_decode_block(data, chroma=True)
    assert back == zz
def test_huffman_dc_prediction():
    zz = [50] + [0] * 63
    data, _ = F.huffman_encode_block(zz, dc_pred=42)
    back, _ = F.huffman_decode_block(data, dc_pred=42)
    assert back == zz
def test_compress_decompress_constant():
    back = F.decompress_block(F.compress_block(CONST128, 90), 90)
    assert back == CONST128
def test_compress_decompress_gradient_close():
    back = F.decompress_block(F.compress_block(GRAD, 95), 95)
    assert max(abs(a - b) for a, b in zip(back, GRAD)) <= 3
def test_compress_decompress_chroma():
    back = F.decompress_block(F.compress_block(CHECK, 98, chroma=True), 98, chroma=True)
    assert max(abs(a - b) for a, b in zip(back, CHECK)) <= 4
def test_compress_rejects_bad_block():
    for bad in ([0] * 63, [256] + [0] * 63, [-1] + [0] * 63):
        try: F.compress_block(bad); assert False
        except ValueError: pass
def test_frame_digest_stable():
    d = F.frame_digest(b"jpeg")
    assert len(d) == 64 and d == F.frame_digest(b"jpeg") and d != F.frame_digest(b"jpef")
def test_compress_stamps_ordered():
    F.compress_block(GRAD)
    assert F.last_compress_ordered() is True and len(F.last_compress_stamps()) == 2
