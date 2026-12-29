import math
import qutipfield as Q

def approx(a, b, tol=1e-9): return abs(a - b) <= tol

def test_sigmax_eigen():
    ev = sorted(Q.sigmax().eigenenergies())
    assert approx(ev[0], -1.0) and approx(ev[1], 1.0)
def test_pauli_algebra():
    assert Q.sigmax() * Q.sigmay() == 1j * Q.sigmaz()
    assert Q.sigmay() * Q.sigmaz() == 1j * Q.sigmax()
def test_pauli_square_identity():
    assert Q.sigmax() * Q.sigmax() == Q.qeye(2)
def test_dagger():
    a = Q.Qobj([[1, 2j], [3, 4]])
    assert a.dag().data == [[1, 3], [-2j, 4]]
def test_basis_and_expect():
    psi = Q.basis(2, 0)
    assert approx(Q.expect(Q.sigmaz(), psi).real, 1.0)
    assert approx(Q.expect(Q.sigmax(), psi).real, 0.0)
def test_trace_and_norm():
    assert approx(Q.sigmaz().tr().real, 0.0)
    assert approx(Q.basis(2, 1).norm(), 1.0)
    assert approx((2 * Q.basis(2, 0)).unit().norm(), 1.0)
def test_tensor_dims_shape():
    t = Q.tensor(Q.sigmax(), Q.sigmaz())
    assert t.shape == (4, 4) and t.dims == [[2, 2], [2, 2]]
    assert approx(t.tr().real, 0.0)
def test_tensor_state_expect():
    psi = Q.tensor(Q.basis(2, 0), Q.basis(2, 1))
    op = Q.tensor(Q.sigmaz(), Q.sigmaz())
    assert approx(Q.expect(op, psi).real, -1.0)
def test_ptrace_bell_like():
    psi = (Q.tensor(Q.basis(2, 0), Q.basis(2, 0)) + Q.tensor(Q.basis(2, 1), Q.basis(2, 1))).unit()
    rho = psi * psi.dag()
    r0 = rho.ptrace(0)
    assert approx(r0.data[0][0].real, 0.5) and approx(r0.data[1][1].real, 0.5) and approx(r0.tr().real, 1.0)
def test_destroy_create_num():
    assert Q.destroy(3).data[0][1] == 1.0 and approx(Q.destroy(3).data[1][2].real, math.sqrt(2))
    n = Q.num(3)
    assert approx(n.data[0][0].real, 0.0) and approx(n.data[1][1].real, 1.0) and approx(n.data[2][2].real, 2.0)
def test_num_expect_on_basis():
    assert approx(Q.expect(Q.num(4), Q.basis(4, 2)).real, 2.0)
def test_expm_zero():
    e = Q.Qobj([[0, 0], [0, 0]]).expm()
    assert e == Q.qeye(2)
def test_expm_sigmax_rotation():
    e = (-0.5j * math.pi / 2 * Q.sigmax()).expm()
    assert approx(abs(e.data[0][1]), math.sqrt(2) / 2, 1e-9)
def test_fidelity():
    a, b = Q.basis(2, 0), Q.basis(2, 1)
    assert approx(Q.fidelity(a, a), 1.0) and approx(Q.fidelity(a, b), 0.0)
def test_scalar_and_add():
    q = Q.sigmaz() + 1
    assert q.data[0][0] == 2 and q.data[1][1] == 0
    assert (Q.sigmax() / 2).data[0][1] == 0.5
def test_sesolve_rabi():
    H = Q.sigmax()
    psi0 = Q.basis(2, 0)
    tlist = [i * 0.01 for i in range(101)]
    out = Q.sesolve(H, psi0, tlist)
    # at t=pi/2 the state has flipped to |1>
    assert approx(abs(out[-1].data[0][0]), math.cos(1.0), 1e-6)
    assert approx(out[-1].norm(), 1.0, 1e-9)
def test_sesolve_stamps_ordered():
    Q.sesolve(Q.sigmaz(), Q.basis(2, 0), [0.0, 0.1, 0.2])
    assert Q.last_call_ordered() is True and len(Q.last_call_stamps()) == 2
def test_qeye_list_dims():
    e = Q.qeye([2, 3])
    assert e.shape == (6, 6) and approx(e.tr().real, 6.0)
def test_eigenenergies_destroy_harmonic():
    H = Q.num(3)
    ev = H.eigenenergies()
    assert len(ev) == 3 and all(approx(a, b) for a, b in zip(ev, [0.0, 1.0, 2.0]))
