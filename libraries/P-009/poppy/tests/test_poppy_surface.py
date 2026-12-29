import math, poppyfield as P
def test_transfer_on_axis(): assert abs(P.transfer_function(0.0,0.0,1.0,0.0)-1.0)<1e-12
def test_transfer_evanescent(): assert P.transfer_function(10.0,0.0,1.0,1.0)==0.0
def test_fresnel_phase(): assert abs(P.fresnel_phase(1.0,0.5,2.0)-math.pi)<1e-12
def test_psf_intensity(): assert P.psf_intensity([1.0,2.0])==9.0
def test_total_power(): assert P.total_power([1.0,2.0,3.0])==6.0
def test_encircled():
    e=P.encircled_energy([1.0,1.0,2.0]); assert e==[0.25,0.5,1.0]
def test_rms_zero_for_constant(): assert P.wavefront_rms([2.0,2.0,2.0])==0.0
def test_rms_value(): assert abs(P.wavefront_rms([0.0,2.0])-1.0)<1e-12
def test_strehl_perfect(): assert P.strehl_from_rms(0.0)==1.0
def test_zernike_defocus(): assert abs(P.zernike_radial(2,0,1.0)-1.0)<1e-12 and abs(P.zernike_radial(2,0,0.0)+1.0)<1e-12
def test_centroid(): assert abs(P.psf_centroid([1.0,3.0],[0.0,2.0])-1.5)<1e-12
def test_wavefront_class():
    w=P.Wavefront([1.0,1.0],[0.1,0.1]); assert w.size()==2 and w.power()==2.0 and w.rms()==0.0 and w.strehl(0.5)==1.0
def test_call_stamps_ordered():
    P.total_power([1.0]); assert P.last_call_ordered() is True
