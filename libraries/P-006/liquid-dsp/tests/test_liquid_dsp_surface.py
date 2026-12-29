import math, liquidfield as L
def close(a, b, tol=1e-9): return abs(a - b) < tol
def test_convolve(): assert L.convolve([1.0, 2.0, 3.0], [1.0, 1.0]) == [1.0, 3.0, 5.0, 3.0]
def test_convolve_empty():
    try: L.convolve([], [1.0]); assert False
    except ValueError: pass
def test_window_hann():
    w = L.window_hann(5); assert len(w) == 5 and close(w[0], 0.0) and close(w[2], 1.0) and close(w[0], w[4])
def test_window_hamming_blackman():
    h = L.window_hamming(5); b = L.window_blackman(5)
    assert close(h[2], 1.0) and close(b[2], 1.0) and close(h[0], 0.08, 1e-9)
def test_lowpass_design():
    t = L.design_lowpass_fir(16, 1000.0, 8000.0); assert len(t) == 16 and close(sum(t), 1.0, 1e-9) and close(t[0], t[-1])
def test_lowpass_response():
    t = L.design_lowpass_fir(32, 1000.0, 8000.0)
    assert L.frequency_response_magnitude(t, 0.0, 8000.0) > 0.99 and L.frequency_response_magnitude(t, 4000.0, 8000.0) < 0.05
def test_bad_cutoff():
    try: L.design_lowpass_fir(8, 5000.0, 8000.0); assert False
    except ValueError: pass
def test_fir_impulse():
    f = L.FIRFilter([1.0, 2.0, 3.0]); assert f.process([1.0, 0.0, 0.0, 0.0]) == [1.0, 2.0, 3.0, 0.0]
def test_fir_gain_and_state():
    f = L.FIRFilter([1.0, 1.0], gain=0.5); assert close(f.dc_gain(), 1.0) and f.process([2.0, 2.0]) == [1.0, 2.0]
    f.gain = 2.0; assert f.gain == 2.0; f.reset(); assert f.process([1.0]) == [2.0]
def test_fir_taps_setter():
    f = L.FIRFilter([1.0]); f.taps = [0.5, 0.5]; assert f.taps == [0.5, 0.5] and f.order() == 1 and f.process([4.0, 4.0]) == [2.0, 4.0]
def test_iir_first_order():
    f = L.IIRFilter([0.5], [1.0, -0.5]); out = f.process([1.0, 0.0, 0.0])
    assert close(out[0], 0.5) and close(out[1], 0.25) and close(out[2], 0.125)
def test_iir_normalisation():
    f = L.IIRFilter([2.0], [2.0, -1.0]); assert f.b == [1.0] and f.a == [1.0, -0.5]
def test_fft_dc_and_impulse():
    spec = L.fft([1.0, 1.0, 1.0, 1.0]); assert close(spec[0][0], 4.0) and close(spec[1][0], 0.0) and close(spec[1][1], 0.0)
    mag = L.fft_magnitude_spectrum([1.0, 0.0, 0.0, 0.0]); assert all(close(m, 1.0) for m in mag)
def test_ifft_roundtrip():
    x = [0.5, -1.0, 2.0, 0.25]; back = L.ifft(L.fft(x)); assert all(close(a, b) for a, b in zip(back, x))
def test_fft_spectrum_peak():
    x = [math.cos(2.0 * math.pi * 2 * n / 16) for n in range(16)]; mag = L.fft_magnitude_spectrum(x)
    assert close(mag[2], 8.0, 1e-6) and mag[2] >= max(mag) - 1e-6 and close(mag[14], 8.0, 1e-6)
def test_resample_identity():
    x = [1.0, -2.0, 0.5, 3.0]; out = L.resample_rational(x, 1, 1); assert len(out) == 4 and all(close(a, b, 1e-6) for a, b in zip(out, x))
def test_resample_upsample_dc():
    out = L.resample_rational([1.0] * 8, 2, 1); assert len(out) == 16 and all(close(v, 1.0, 1e-6) for v in out[2:-2])
def test_resample_downsample_length():
    out = L.resample_rational([1.0] * 8, 1, 2); assert len(out) == 4 and all(close(v, 1.0, 1e-6) for v in out[1:-1])
def test_agc_levels_block():
    a = L.AGC(target=1.0); out = a.process([0.25, -0.25, 0.25, -0.25])
    rms = math.sqrt(sum(v * v for v in out) / len(out)); assert close(rms, 1.0) and close(a.gain, 4.0)
def test_agc_target_setter():
    a = L.AGC(target=0.5); a.target = 2.0; assert a.target == 2.0
def test_bpsk_roundtrip():
    bits = [1, 0, 1, 1, 0]; assert L.demodulate_bpsk(L.modulate_bpsk(bits)) == bits
def test_qpsk_roundtrip():
    syms = [0, 1, 2, 3, 2, 0]; assert L.demodulate_qpsk(L.modulate_qpsk(syms)) == syms
def test_ask_roundtrip():
    bits = [0, 1, 1, 0, 1]; assert L.demodulate_ask(L.modulate_ask(bits)) == bits
def test_qam16_roundtrip():
    syms = list(range(16)); assert L.demodulate_qam16(L.modulate_qam16(syms)) == syms
def test_crc_known():
    assert L.crc16([0x31, 0x32, 0x33, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39]) == 0x29B1
def test_frame_roundtrip_and_check():
    fr = L.frame_assemble([72, 105]); assert L.frame_check(fr) is True
    bad = list(fr); bad[10] ^= 0xFF; assert L.frame_check(bad) is False
def test_framesync_lock():
    s = L.FrameSync(); stream = [1, -1] * 4 + [1, 1, -1, 1, 1, -1, 1, -1, -1] 
    blk = [1.0 if b else -1.0 for b in L.SYNC_WORD] + [0.5, -0.5]
    r1 = s.process_block(blk); assert r1["peak"] == 8.0 and r1["index"] == 0
    s.process_block(blk); assert s.is_locked() is True
def test_framesync_no_lock_single_block():
    s = L.FrameSync(); blk = [1.0 if b else -1.0 for b in L.SYNC_WORD]; s.process_block(blk); assert s.is_locked() is False
def test_pll_recovers_bpsk():
    import math as m
    bits = [1, 0, 1, 1, 0, 1, 0, 0] * 6; sps = 8; ph0 = 0.4; i_s = []; q_s = []
    for idx, b in enumerate(bits):
        sym = 1.0 if b else -1.0
        for k in range(sps): i_s.append(sym * m.cos(ph0)); q_s.append(sym * m.sin(ph0))
    pll = L.CarrierPLL(); out = pll.process(i_s, q_s)
    sampled = out["i"][4::sps]; got = [1 if v >= 0 else 0 for v in sampled]
    assert got == bits and pll.is_locked() is True
def test_pll_phase_setter():
    p = L.CarrierPLL(); p.phase = 0.25; assert p.phase == 0.25; p.alpha = 0.1; assert p.alpha == 0.1
