import math, gmshfield as G
A=[0.0,0,0]; B=[1.0,0,0]; C=[0.0,1.0,0]; D=[0.0,0,1.0]
def test_triangle_area(): assert abs(G.triangle_area(A,B,C)-0.5)<1e-12
def test_tetra_volume(): assert abs(G.tetra_volume(A,B,C,D)-1.0/6.0)<1e-12
def test_edge_lengths():
    e=G.edge_lengths([A,B,C]); assert abs(e[0]-1.0)<1e-12 and abs(e[1]-math.sqrt(2))<1e-12
def test_centroid():
    c=G.centroid([A,B,C]); assert abs(c[0]-1/3)<1e-12 and abs(c[1]-1/3)<1e-12 and c[2]==0.0
def test_surface_area():
    assert abs(G.mesh_surface_area([A,B,C],[[0,1,2]])-0.5)<1e-12
def test_mesh_volume():
    assert abs(G.mesh_volume([A,B,C,D],[[0,1,2,3]])-1.0/6.0)<1e-12
def test_bounding_box():
    bb=G.bounding_box([A,B,C,D]); assert bb==[[0.0,1.0],[0.0,1.0],[0.0,1.0]]
def test_quality_equilateral():
    q=G.triangle_quality([0.0,0,0],[1.0,0,0],[0.5,math.sqrt(3)/2,0]); assert abs(q-1.0)<1e-9
def test_mesh_class():
    m=G.Mesh([A,B,C,D],triangles=[[0,1,2]],tetrahedra=[[0,1,2,3]])
    assert m.node_count()==4 and m.element_count()==2
    assert abs(m.surface_area()-0.5)<1e-12 and abs(m.volume()-1.0/6.0)<1e-12
def test_call_stamps_ordered():
    G.triangle_area(A,B,C); assert G.last_call_ordered() is True
