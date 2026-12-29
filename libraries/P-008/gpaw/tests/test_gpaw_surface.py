import math, gpawfield as G
def test_grid_points():
    assert G.grid_points([10.0,5.0],0.5)==[20,10]
def test_grid_spacing_actual():
    s=G.grid_spacing_actual([10.0],0.3); assert abs(s[0]-10.0/33)<1e-9
def test_laplacian_constant_zero():
    assert G.laplacian_1d([1.0,1.0,1.0,1.0],0.5)==[0.0,0.0,0.0,0.0]
def test_laplacian_sine():
    xs=[math.sin(2*math.pi*i/8) for i in range(8)]; lap=G.laplacian_1d(xs,1.0)
    assert abs(lap[2]-(xs[1]-2*xs[2]+xs[3]))<1e-9
def test_density():
    d=G.density_from_wavefunctions([[1.0,2.0]], [2.0]); assert d==[2.0,8.0]
def test_normalise():
    wf=G.normalise([3.0,4.0],1.0); assert abs(sum(v*v for v in wf)-1.0)<1e-9
def test_kinetic_energy_positive_for_sine():
    xs=[math.sin(2*math.pi*i/16) for i in range(16)]; wf=G.normalise(xs,1.0); assert G.kinetic_energy_1d(wf,1.0)>0
def test_expectation_position():
    assert abs(G.expectation_position([0.0,1.0,0.0],[0.0,1.0,2.0],1.0)-1.0)<1e-9
def test_total_and_hartree():
    assert abs(G.total_energy(1.0,[1.0,1.0],[0.5,0.5],1.0)-2.0)<1e-9
    assert abs(G.hartree_energy_1d([1.0,2.0],[3.0,4.0],0.5)-5.5)<1e-9
def test_call_stamps_ordered():
    G.normalise([1.0,2.0],0.5); assert G.last_call_ordered() is True
