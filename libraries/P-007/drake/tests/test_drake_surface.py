import math, drakefield as F
def test_pendulum_equilibrium(): assert abs(F.pendulum_accel(0.0,0.0))<1e-12
def test_pendulum_step_moves():
    s=F.pendulum_step([0.5,0.0],0.0,0.01); assert s[0]!=0.5
def test_cartpole_upright_no_force():
    a=F.cartpole_accel(0,0,0,0,0.0); assert abs(a[0])<1e-9 and abs(a[1])<1e-9
def test_rotation_z(): 
    v=F.matvec(F.rotation_z(math.pi/2),[1,0,0]); assert abs(v[0])<1e-9 and abs(v[1]-1)<1e-9
def test_rotation_x_identity(): assert F.matvec(F.rotation_x(0),[1,2,3])==[1.0,2.0,3.0]
def test_matmul_identity(): assert F.matmul(F.rotation_z(0),F.rotation_z(0))==[[1.0,0.0,0.0],[0.0,1.0,0.0],[0.0,0.0,1.0]]
def test_transform():
    T=F.compose_transform(F.rotation_z(0),[1,2,3]); assert F.apply_transform(T,[1,1,1])==[2.0,3.0,4.0]
def test_quat_identity():
    R=F.quat_to_matrix([1,0,0,0]); assert R==[[1.0,0.0,0.0],[0.0,1.0,0.0],[0.0,0.0,1.0]]
def test_pid():
    u,i=F.pid_step(1.0,0.0,0.0,0.1,kp=2.0); assert u==2.0 and abs(i-0.1)<1e-12
def test_euler():
    traj=F.euler_integrate(lambda s: [1.0],[0.0],0.5,2); assert traj[-1]==[1.0]
def test_energy():
    assert F.kinetic_energy_pendulum(0,2.0)==2.0 and abs(F.potential_energy_pendulum(0)+9.81)<1e-9
def test_digest(): assert len(F.system_digest([1,2]))==64
def test_stamps():
    F.pendulum_step([0.1,0.0],0.0,0.01); assert F.last_run_ordered() is True
