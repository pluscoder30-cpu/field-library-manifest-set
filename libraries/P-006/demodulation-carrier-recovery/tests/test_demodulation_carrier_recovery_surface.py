import math, demodfield as D
def test_modulations_list(): assert D.MODULATIONS==["BPSK","QPSK"]
def test_mix_to_baseband_dc():
 s=[math.cos(2*math.pi*0.25*n) for n in range(8)]; out=D.mix_to_baseband(s,0.25,1.0)
 assert abs(out["i"][0]-1.0)<1e-9 and abs(out["q"][0])<1e-9 and abs(sum(out["i"])/len(out["i"])-0.5)<1e-9
def test_mix_bad_rate():
 try: D.mix_to_baseband([1.0],0.1,0.0); assert False
 except ValueError: pass
def test_lowpass():
 assert D.lowpass_moving_average([1.0,1.0,1.0,1.0],2)==[1.0,1.0,1.0,1.0]
def test_bpsk_modulate_shape():
 m=D.bpsk_modulate([1,0],8); assert len(m["i"])==16 and m["i"][0]==1.0 and abs(m["i"][8]+1.0)<1e-12
def test_bpsk_roundtrip_no_offset():
 m=D.bpsk_modulate([1,0,1,1,0,1],8); s=D.sample_at_symbols(m["i"],m["q"],8,0); assert D.demodulate_bpsk(s["i"],s["q"])==[1,0,1,1,0,1]
def test_qpsk_roundtrip():
 m=D.qpsk_modulate([0,1,2,3],8); s=D.sample_at_symbols(m["i"],m["q"],8,0); assert D.demodulate_qpsk(s["i"],s["q"])==[0,1,2,3]
def test_qpsk_bad_symbol():
 try: D.qpsk_modulate([4]); assert False
 except ValueError: pass
def test_costas_recovers_phase_offset():
 bits=[1,0,1,1,0,0,1,0]*6; m=D.bpsk_modulate(bits,8,carrier_phase=0.35)
 r=D.costas_recover(m["i"],m["q"]); s=D.sample_at_symbols(r["i"],r["q"],8,0)
 assert D.demodulate_bpsk(s["i"][6:],s["q"][6:])==bits[6:]
def test_costas_locks():
 m=D.bpsk_modulate([1,0,1,1]*8,8,carrier_phase=0.3); r=D.costas_recover(m["i"],m["q"]); assert r["locked"] is True
def test_not_locked_short():
 r=D.CarrierRecovery(); r.process([1.0],[0.0]); assert r.is_locked() is False
def test_estimate_phase_offset():
 m=D.bpsk_modulate([1,1,0,0,1,0],16,carrier_phase=0.4); est=D.estimate_phase_offset(m["i"],m["q"]); assert abs(abs(est)-0.4)<0.05 or abs(abs(est)- (math.pi-0.4))<0.05
def test_length_mismatch():
 try: D.CarrierRecovery().process([1.0],[1.0,2.0]); assert False
 except ValueError: pass
def test_timing_offset_peaks():
 i=[0.0]*32; q=[0.0]*32
 for k in range(3,32,8): i[k]=2.0
 assert D.estimate_timing_offset(i,q,8)==3
def test_symbol_timing_recover():
 i=[0.0]*32; q=[0.0]*32
 for k in range(3,32,8): i[k]=2.0
 r=D.symbol_timing_recover(i,q,8); assert r["offset"]==3 and r["indices"]==[3,11,19,27]
def test_demodulate_stream():
 bits=[1,0,1,1,0,1,0,0]*4; m=D.bpsk_modulate(bits,8,carrier_phase=0.25)
 r=D.demodulate_stream(m["i"],m["q"],8); assert r["bits"][8:]==bits[8:] and r["locked"] is True
def test_phase_frequency_properties():
 c=D.CarrierRecovery(0.08,0.003,0.1,0.01); assert abs(c.phase-0.1)<1e-12 and abs(c.frequency-0.01)<1e-12
 c.phase=0.5; assert abs(c.phase-0.5)<1e-12
def test_errors_shrink():
 m=D.bpsk_modulate([1,0]*20,8,carrier_phase=0.4); r=D.costas_recover(m["i"],m["q"])
 head=sum(abs(e) for e in r["errors"][:8])/8; tail=sum(abs(e) for e in r["errors"][-8:])/8; assert tail<head
