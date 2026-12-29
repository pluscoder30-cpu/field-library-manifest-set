import math, pinocchiofield as P
def test_identity_rotation():
    R=P.joint_transform(0.0); assert R==[[1.0,0.0,0.0],[0.0,1.0,0.0],[0.0,0.0,1.0]]
def test_quarter_turn_z():
    R=P.joint_transform(math.pi/2); assert abs(R[0][0])<1e-9 and abs(R[1][0]-1.0)<1e-9
def test_fk_straight():
    assert P.end_effector([1.0,1.0],[0.0,0.0])==[2.0,0.0,0.0]
def test_fk_bent():
    e=P.end_effector([1.0,1.0],[0.0,math.pi/2]); assert abs(e[0]-1.0)<1e-9 and abs(e[1]-1.0)<1e-9
def test_fk_positions_count():
    pos=P.forward_kinematics([1.0,2.0,1.0],[0.1,0.2,0.3]); assert len(pos)==4
def test_centre_of_mass_straight():
    com=P.centre_of_mass([2.0],[0.0],[4.0]); assert abs(com[0]-1.0)<1e-9
def test_kinetic_energy_link():
    assert abs(P.kinetic_energy_link(2.0,[3.0,0.0,0.0])-9.0)<1e-9
def test_gravity_torques_zero_at_vertical_down():
    # angles -pi/2 => cos=0 => torques ~0
    t=P.gravity_torques_2link(1.0,1.0,1.0,1.0,-math.pi/2,0.0); assert abs(t[0])<1e-8 and abs(t[1])<1e-8
def test_mass_matrix_symmetric_positive():
    M=P.mass_matrix_2link(1.0,1.0,1.0,1.0,0.3); assert M[0][1]==M[1][0] and M[0][0]>0 and M[1][1]>0
def test_call_stamps_ordered():
    P.end_effector([1.0],[0.2]); assert P.last_call_ordered() is True
