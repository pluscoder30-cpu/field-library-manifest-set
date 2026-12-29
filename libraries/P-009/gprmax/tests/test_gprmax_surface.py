import math, gprmaxfield as G
def test_courant(): assert abs(G.courant_number(1,0.01,1e-11)-0.299792458)<1e-9
def test_stable(): assert G.is_stable(1,0.01,1e-11) is True and G.is_stable(1,0.001,1e-9) is False
def test_grid_count(): assert G.grid_count([10,20,5])==1000
def test_fdtd_step_shapes():
    E,H=G.fdtd_1d_step([0.0,1.0,0.0],[0.0,0.0],8.85e-12,1.256e-6,0.01,1e-11); assert len(E)==3 and len(H)==2
def test_gaussian_pulse_peak(): assert abs(G.gaussian_pulse(1.0,1.0,0.5)-1.0)<1e-12
def test_energy(): assert abs(G.field_energy([3.0,4.0],[0.0],1.0)-25.0)<1e-9
def test_max_field(): assert G.max_field([-2.0,5.0,1.0])==5.0
def test_reflection(): assert abs(G.reflection_coefficient(50.0,100.0)-1/3)<1e-12
def test_impedance_free_space(): assert abs(G.wave_impedance(8.854e-12,1.2566e-6)-376.99)<0.5
def test_grid_state_steps():
    g=G.FDTDGrid([0.0,1.0,0.0],[0.0,0.0],8.85e-12,1.256e-6,0.01,1e-11); g.step(); g.step(); assert g.energy()>=0
def test_ordered():
    G.courant_number(1,0.01,1e-11); assert G.last_call_ordered() is True
def test_fdtd_zero_field_stays():
    E,H=G.fdtd_1d_step([0.0,0.0],[0.0],1.0,1.0,1.0,0.1); assert E==[0.0,0.0]
