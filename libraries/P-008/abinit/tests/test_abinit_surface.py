import math, abinitfield as A
CUBIC=[[4.0,0,0],[0,4.0,0],[0,0,4.0]]
def test_ha_ev_roundtrip():
    assert abs(A.ev_to_ha(A.ha_to_ev(2.0))-2.0)<1e-9
def test_bohr_ang():
    assert abs(A.bohr_to_ang(1.0)-0.529177210903)<1e-12
def test_cell_volume_cubic():
    assert abs(A.cell_volume(CUBIC)-64.0)<1e-9
def test_reciprocal_cubic():
    r=A.reciprocal(CUBIC); assert abs(r[0][0]-2*math.pi/4.0)<1e-9 and abs(r[0][1])<1e-12
def test_plane_wave_count_positive():
    assert A.plane_wave_count(CUBIC,0.5)>=1
def test_plane_wave_count_monotonic():
    assert A.plane_wave_count(CUBIC,1.0)>=A.plane_wave_count(CUBIC,0.2)
def test_dos_grid():
    centres,hist=A.density_of_states_grid([-0.5,0.0,0.4,2.0],-1.0,1.0,4); assert sum(hist)==3 and len(centres)==4
def test_scf_step_and_converged():
    assert abs(A.scf_step({"kin":1.0,"pot":-3.5})- -2.5)<1e-9
    assert A.scf_converged([1.0,1.0+1e-7]) is True and A.scf_converged([1.0,2.0]) is False
def test_fermi_limits():
    assert abs(A.fermi_broadening(0.0,0.0,0.1)-0.5)<1e-9 and A.fermi_broadening(10.0,0.0,0.1)==0.0
def test_band_gap():
    assert abs(A.band_gap([-1.0,-0.5],[0.5,1.0])-1.0)<1e-9
def test_call_stamps_ordered():
    A.cell_volume(CUBIC); assert A.last_call_ordered() is True
