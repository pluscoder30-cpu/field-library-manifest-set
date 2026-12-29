import numbafield as nb
@nb.njit
def _squares(xs):
    out=[0.0]*len(xs)
    for i in nb.prange(len(xs)): out[i]=float(xs[i]*xs[i])
    return out
@nb.njit(parallel=True)
def _scale_add(xs, k):
    out=[0.0]*len(xs)
    for i in nb.prange(len(xs)): out[i]=xs[i]*k+1.0
    return out
@nb.jit(nopython=True)
def _total(xs):
    s=0.0
    for i in range(len(xs)): s+=xs[i]
    return s
def test_njit_direct():
    assert _squares([1,2,3,4])==[1.0,4.0,9.0,16.0] and _squares.py_func is not None
def test_njit_parallel_param():
    assert _scale_add([1.0,2.0,3.0], 2.0)==[3.0,5.0,7.0] and _scale_add.parallel is True
def test_jit_alias():
    assert _total([1.5,2.5,4.0])==8.0
def test_prange_values():
    assert list(nb.prange(5))==[0,1,2,3,4] and list(nb.prange(2,8,2))==[2,4,6] and len(nb.prange(4))==4
def test_prange_in_kernel_matches_range():
    a=[float(i) for i in range(6)]
    assert _squares(a)==[float(i*i) for i in range(6)]
def test_vectorize_basic():
    @nb.vectorize
    def inc(x): return x+1.0
    assert inc([1.0,2.0,3.0])==[2.0,3.0,4.0] and inc.py_func(0.0)==1.0
def test_vectorize_out_param():
    @nb.vectorize
    def dbl(x): return x*2.0
    out=[0.0]*3; r=dbl([1.0,2.0,3.0], out=out)
    assert r is out and out==[2.0,4.0,6.0]
def test_objmode_block():
    @nb.njit
    def f(x):
        with nb.objmode(y="float64"):
            y=x*3.0
        return y
    assert f(2.0)==6.0
def test_threads_surface():
    nb.set_num_threads(4); assert nb.get_num_threads()==4; nb.set_num_threads(1); assert nb.get_num_threads()==1
def test_threads_rejects_zero():
    try:
        nb.set_num_threads(0); assert False
    except ValueError: pass
def test_nested_kernel_calls():
    @nb.njit
    def inner(x): return x+10.0
    @nb.njit
    def outer(xs): return [inner(x) for x in xs]
    assert outer([0.0,1.0])==[10.0,11.0]
def test_inspect_types():
    assert _squares.inspect_types()=={"_squares": "compiled"}
