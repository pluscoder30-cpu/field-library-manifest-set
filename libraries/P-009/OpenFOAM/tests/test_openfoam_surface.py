import math, openfoamfield as F
def test_reynolds(): assert abs(F.reynolds(1.0,2.0,0.5,0.01)-100.0)<1e-9
def test_cfl(): assert abs(F.cfl_number(2.0,0.01,0.1)-0.2)<1e-12
def test_cell_volume(): assert F.cell_volume([2.0,3.0,4.0])==24.0
def test_face_flux(): assert F.face_flux([1.0,2.0,3.0],[0.5,0.0,0.0])==0.5
def test_divergence_balanced(): assert F.divergence([1.0,-1.0,2.0,-2.0],2.0)==0.0
def test_divergence_value(): assert abs(F.divergence([3.0],2.0)-1.5)<1e-12
def test_gradient_constant_zero():
    g=F.gradient_gauss([1.0,1.0],[[1.0,0,0],[-1.0,0,0]],1.0); assert g==[0.0,0.0,0.0]
def test_residual_norm(): assert abs(F.residual_norm([3.0,4.0])-5.0)<1e-12
def test_pressure_coefficient(): assert abs(F.pressure_coefficient(3.0,1.0,1.0,2.0)-1.0)<1e-12
def test_field_class():
    f=F.Field([1.0,2.0,3.0]); assert f.size()==3 and abs(f.mean()-2.0)<1e-12 and f.scaled(2.0)==[2.0,4.0,6.0]
def test_call_stamps_ordered():
    F.reynolds(1.0,1.0,1.0,1.0); assert F.last_call_ordered() is True
