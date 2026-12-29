import math, filterfield as F
def test_convolve_direct():
 assert F.convolve_direct([1.0,2.0,3.0],[1.0,1.0])==[1.0,3.0,5.0,3.0]
def test_convolve_identity():
 assert F.convolve_direct([2.0,-1.0,4.0],[1.0])==[2.0,-1.0,4.0]
def test_convolve_empty():
 try: F.convolve_direct([], [1.0]); assert False
 except ValueError: pass
def test_convolve_same():
 assert F.convolve_same([1.0,2.0,3.0],[1.0,1.0,1.0])==[3.0,6.0,5.0]
def test_convolve_valid():
 assert F.convolve_valid([1.0,2.0,3.0,4.0],[1.0,1.0])==[3.0,5.0,7.0]
def test_correlate():
 assert F.correlate([1.0,2.0,3.0],[1.0,2.0])==F.convolve_direct([1.0,2.0,3.0],[2.0,1.0])
def test_overlap_add_matches_direct():
 s=[float(i) for i in range(1,10)]; k=[0.5,1.0,-0.25]
 a=F.overlap_add_convolve(s,k,3); b=F.convolve_direct(s,k)
 assert len(a)==len(b) and all(abs(x-y)<1e-9 for x,y in zip(a,b))
def test_moving_average():
 assert F.moving_average([1.0,2.0,3.0],2)==[1.0,1.5,2.5]
def test_fir_impulse():
 f=F.FIRFilter([1.0,2.0,3.0]); assert f.process([1.0,0.0,0.0,0.0])==[1.0,2.0,3.0,0.0]
def test_fir_gain_and_dc():
 f=F.FIRFilter([1.0,1.0],gain=0.5); assert abs(f.dc_gain()-1.0)<1e-12 and f.process([2.0,2.0])==[1.0,2.0]
 f.gain=2.0; assert f.gain==2.0
def test_fir_taps_setter_and_order():
 f=F.FIRFilter([1.0]); f.taps=[0.5,0.5]; assert f.taps==[0.5,0.5] and f.order()==1 and f.process([4.0,4.0])==[2.0,4.0]
def test_fir_reset():
 f=F.FIRFilter([1.0,1.0]); f.process([1.0,1.0]); f.reset(); assert f.process([1.0])==[1.0]
def test_iir_first_order():
 f=F.IIRFilter([0.5],[1.0,-0.5]); out=f.process([1.0,0.0,0.0]); assert abs(out[0]-0.5)<1e-12 and abs(out[1]-0.25)<1e-12 and abs(out[2]-0.125)<1e-12
def test_iir_fir_special_case():
 f=F.IIRFilter([1.0,2.0],[1.0]); assert f.process([1.0,0.0,0.0])==[1.0,2.0,0.0]
def test_iir_normalisation():
 f=F.IIRFilter([2.0],[2.0,-1.0]); assert f.b==[1.0] and f.a==[1.0,-0.5]
def test_lowpass_design():
 t=F.design_lowpass_fir(16,1000.0,8000.0); assert len(t)==16 and abs(sum(t)-1.0)<1e-9 and abs(t[0]-t[-1])<1e-9
def test_lowpass_response():
 t=F.design_lowpass_fir(32,1000.0,8000.0); assert F.frequency_response_magnitude(t,0.0,8000.0)>0.99 and F.frequency_response_magnitude(t,4000.0,8000.0)<0.05
def test_highpass_design():
 t=F.design_highpass_fir(16,2000.0,8000.0); assert abs(sum(t))<1e-9 and F.frequency_response_magnitude(t,0.0,8000.0)<1e-6
def test_apply_gain():
 assert F.apply_gain([1.0,-2.0],0.5)==[0.5,-1.0]
def test_bad_cutoff():
 try: F.design_lowpass_fir(8,5000.0,8000.0); assert False
 except ValueError: pass
