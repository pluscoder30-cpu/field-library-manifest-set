import math, tidy3dfield as T
def test_grid_spacing(): assert abs(T.grid_spacing(1.5,15.0)-0.1)<1e-12
def test_courant_positive():
    dt=T.courant_dt(0.1,0.1,0.1); assert 0<dt<1e-9
def test_courant_scales():
    assert abs(T.courant_dt(0.2,0.2,0.2)/T.courant_dt(0.1,0.1,0.1)-2.0)<1e-9
def test_total_cells(): assert T.total_cells([10,20,30])==6000
def test_time_steps(): assert T.time_steps(1.0,0.3)==4
def test_fresnel_same_medium(): assert T.fresnel_reflection(1.5,1.5)==0.0 and T.fresnel_transmission(1.5,1.5)==1.0
def test_fresnel_air_glass():
    r=T.fresnel_reflection(1.0,1.5); assert abs(r-0.04)<1e-12 and abs(T.fresnel_transmission(1.0,1.5)-0.96)<1e-12
def test_effective_index(): assert abs(T.effective_index([0.5,0.5],[1.0,2.0])-1.5)<1e-12
def test_domain_volume(): assert T.domain_volume([2.0,3.0,4.0])==24.0
def test_field_energy(): assert abs(T.field_energy([2.0],[3.0])-18.0)<1e-9
def test_simulation_class():
    s=T.Simulation([1.0,1.0,1.0],[10,10,10]); assert s.cells()==1000 and s.volume()==1.0
    sp=s.spacings(); assert all(abs(v-0.1)<1e-12 for v in sp) and s.dt()>0
def test_call_stamps_ordered():
    T.total_cells([2,2]); assert T.last_call_ordered() is True
