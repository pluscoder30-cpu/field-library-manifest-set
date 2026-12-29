import math, modulationfield as M
def test_modulations_list(): assert M.MODULATIONS==["AM","FM","PM","SSB","ASK","FSK","BPSK","QPSK","QAM16","QAM64"]
def test_carrier():
 c=M.carrier(8,0.25,1.0); assert len(c)==8 and abs(c[0]-1.0)<1e-12 and abs(c[1])<1e-9 and abs(c[2]+1.0)<1e-9
def test_carrier_bad_rate():
 try: M.carrier(4,100.0,0.0); assert False
 except ValueError: pass
def test_power_and_peak():
 assert abs(M.signal_power([1.0,-1.0,1.0,-1.0])-1.0)<1e-12 and M.peak_amplitude([0.5,-2.0,1.0])==2.0
def test_am_index(): assert abs(M.am_modulation_index(0.5,2.0)-0.25)<1e-12
def test_am_modulate_peak():
 msg=[0.0]*16; out=M.am_modulate(msg,1000.0,8000.0,depth=0.5,carrier_amplitude=2.0); assert abs(out[0]-2.0)<1e-12 and abs(M.peak_amplitude(out)-2.0)<1e-9
def test_am_depth_scales_envelope():
 hi=M.am_modulate([1.0]*8,1000.0,8000.0,depth=1.0); lo=M.am_modulate([1.0]*8,1000.0,8000.0,depth=0.0)
 assert abs(hi[0]-2.0)<1e-12 and abs(lo[0]-1.0)<1e-12
def test_am_bad_depth():
 try: M.am_modulate([0.0],1000.0,8000.0,depth=1.5); assert False
 except ValueError: pass
def test_am_roundtrip():
 msg=[math.cos(2*math.pi*125.0*n/8000.0) for n in range(128)]
 s=M.am_modulate(msg,1000.0,8000.0,depth=0.5); r=M.am_demodulate(s,1000.0,8000.0,depth=0.5)
 assert max(abs(a-b) for a,b in zip(msg[16:],r[16:]))<0.05
def test_lowpass(): assert M.lowpass_moving_average([1.0,1.0,1.0,1.0],2)==[1.0,1.0,1.0,1.0]
def test_fm_index_and_carson():
 assert abs(M.fm_modulation_index(500.0,250.0)-2.0)<1e-12 and M.carson_bandwidth(500.0,250.0)==1500.0
def test_fm_modulate_zero_message_is_carrier():
 out=M.fm_modulate([0.0]*8,0.25,1.0,100.0); ref=M.carrier(8,0.25,1.0)
 assert max(abs(a-b) for a,b in zip(out,ref))<1e-9
def test_fm_demodulate_constant_message():
 s=M.fm_modulate([0.5]*64,1000.0,8000.0,500.0); r=M.fm_demodulate(s,1000.0,8000.0,500.0)
 assert abs(sum(r[8:])/len(r[8:])-0.5)<0.05
def test_pm_modulate_zero_message_is_carrier():
 out=M.pm_modulate([0.0]*8,0.25,1.0,0.5); ref=M.carrier(8,0.25,1.0)
 assert max(abs(a-b) for a,b in zip(out,ref))<1e-9
def test_pm_demodulate_constant_message():
 s=M.pm_modulate([0.4]*64,1000.0,8000.0,0.5); r=M.pm_demodulate(s,1000.0,8000.0,0.5)
 assert abs(sum(r)/len(r)-0.4)<0.05
def test_ssb_upper_shifts_up():
 msg=[math.cos(2*math.pi*500.0*n/8000.0) for n in range(64)]; s=M.ssb_modulate(msg,1000.0,8000.0,"upper")
 assert abs(M.dominant_frequency(s,8000.0)-1500.0)<1e-9
def test_ssb_lower_shifts_down():
 msg=[math.cos(2*math.pi*500.0*n/8000.0) for n in range(64)]; s=M.ssb_modulate(msg,1000.0,8000.0,"lower")
 assert abs(M.dominant_frequency(s,8000.0)-500.0)<1e-9
def test_ssb_bad_sideband():
 try: M.ssb_modulate([0.0,0.1],1000.0,8000.0,"middle"); assert False
 except ValueError: pass
def test_sideband_quantities():
 assert abs(M.am_sideband_power(100.0,0.5)-6.25)<1e-12 and abs(M.am_total_power(100.0,0.5)-112.5)<1e-12
 assert abs(M.am_efficiency(1.0)-1.0/3.0)<1e-12 and abs(M.am_efficiency(0.5)-0.25/2.25)<1e-12
def test_constellation_qpsk_point():
 p=M.constellation_point("QPSK",0); s=1.0/math.sqrt(2.0); assert abs(p[0]-s)<1e-12 and abs(p[1]-s)<1e-12
def test_constellation_sizes():
 assert len(M.constellation_points("BPSK"))==2 and len(M.constellation_points("QAM16"))==16 and len(M.constellation_points("QAM64"))==64
def test_constellation_bad_symbol():
 try: M.constellation_point("QAM16",16); assert False
 except ValueError: pass
def test_qam_energy_and_distance():
 assert abs(M.average_symbol_energy("QAM16")-1.0)<1e-9 and abs(M.average_symbol_energy("QAM64")-1.0)<1e-9
 assert abs(M.minimum_distance("QAM16")-2.0/math.sqrt(10.0))<1e-9 and abs(M.minimum_distance("BPSK")-2.0)<1e-12
def test_ask_roundtrip():
 s=M.ask_modulate([1,0,1,1,0],8); assert len(s)==40 and M.demodulate_ask(s,8)==[1,0,1,1,0]
def test_fsk_roundtrip():
 s=M.fsk_modulate([1,0,1,0],8,1000.0,2000.0,8000.0); assert M.demodulate_fsk(s,8,1000.0,2000.0,8000.0)==[1,0,1,0]
def test_bpsk_roundtrip():
 m=M.bpsk_modulate([1,0,1,1,0,1],8); s=M.sample_at_symbols(m["i"],m["q"],8,0); assert M.demodulate_bpsk(s["i"],s["q"])==[1,0,1,1,0,1]
def test_qpsk_roundtrip():
 m=M.qpsk_modulate([0,1,2,3],8); s=M.sample_at_symbols(m["i"],m["q"],8,0); assert M.demodulate_qpsk(s["i"],s["q"])==[0,1,2,3]
def test_qam16_roundtrip():
 syms=[0,3,9,15,5,10]; m=M.qam_modulate(syms,"QAM16",8); s=M.sample_at_symbols(m["i"],m["q"],8,0); assert M.demodulate_qam(s["i"],s["q"],"QAM16")==syms
def test_qam64_roundtrip():
 syms=[0,17,42,63,7,56]; m=M.qam_modulate(syms,"QAM64",4); s=M.sample_at_symbols(m["i"],m["q"],4,0); assert M.demodulate_qam(s["i"],s["q"],"QAM64")==syms
def test_generic_modulate_demodulate():
 m=M.modulate("QAM16",[1,2,3],8); assert M.demodulate("QAM16",m["i"],m["q"],8)==[1,2,3]
 m=M.modulate("BPSK",[1,0,1],8); assert M.demodulate("BPSK",m["i"],m["q"],8)==[1,0,1]
def test_generic_bad_scheme():
 try: M.modulate("AM",[1],8); assert False
 except ValueError: pass
def test_modulator_properties():
 mod=M.Modulator(1000.0,8000.0,0.5,500.0,0.5)
 assert mod.carrier_freq==1000.0 and mod.depth==0.5 and mod.deviation==500.0
 mod.depth=0.25; assert mod.depth==0.25
def test_modulator_blocks():
 mod=M.Modulator(); out=mod.am([0.0]*8); assert len(out)==8 and mod.blocks_run()==1 and mod.is_ordered() is True
 mod.fm([0.0]*8); assert mod.blocks_run()==2 and mod.is_ordered() is True
def test_length_mismatch():
 try: M.demodulate_qpsk([1.0],[1.0,2.0]); assert False
 except ValueError: pass
