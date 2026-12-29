import math, openemsfield as G
def test_mesh_count(): assert G.mesh_count([[0.0,0.1,0.2],[0.0,0.5]])==5
def test_mesh_spacing(): assert G.mesh_spacing([[0.0,0.25],[1.0,2.0]])==[0.25,1.0]
def test_courant(): assert abs(G.courant_number(0.01,1e-11)-0.299792458)<1e-9
def test_fdtd_step(): 
    E,H=G.fdtd_1d_step([0.0,1.0,0.0],[0.0,0.0],8.85e-12,1.256e-6,0.01,1e-11); assert len(E)==3
def test_excitation_peak(): assert abs(G.gaussian_excitation(1.0,1.0,1e9)-1.0)<1e-12
def test_port(): assert G.port_resistance(50.0,1.0)==50.0 and G.port_power(50.0,2.0)==100.0
def test_impedance(): assert abs(G.wave_impedance(8.854e-12,1.2566e-6)-376.99)<0.5
def test_energy(): assert abs(G.field_energy([3.0,4.0],[0.0],1.0)-25.0)<1e-9
def test_dft_sum(): assert G.dft_sum([1.0,2.0,3.0],[1.0,1.0,1.0])==6.0
def test_solver_state():
    g=G.SolverGrid([0.0,1.0,0.0],[0.0,0.0],8.85e-12,1.256e-6,0.01,1e-11); g.step(); assert g.energy()>=0
def test_ordered():
    G.courant_number(0.01,1e-11); assert G.last_call_ordered() is True
