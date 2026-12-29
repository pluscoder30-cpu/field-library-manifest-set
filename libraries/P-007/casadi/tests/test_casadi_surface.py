import casadifield as F
x=F.SX.sym("x"); y=F.SX.sym("y")
def test_eval_add(): assert (x+y).eval({"x":1,"y":2})==3.0
def test_eval_mul_sin(): assert abs(F.sin(x).eval({"x":0.0}))<1e-12
def test_jacobian():
    e=x*x*y; assert F.jacobian(e,[x,y],{"x":2,"y":3})==[12.0,4.0]
def test_hessian(): assert F.hessian(x**3,x,{"x":2.0})==12.0
def test_function():
    fn=F.Function("f",[x,y],[x*y+1]); assert fn(x=3,y=4)==[13.0]
def test_sin_deriv(): assert abs(F.sin(x).deriv(x).eval({"x":0.0})-1.0)<1e-12
def test_exp_log(): assert abs(F.exp(F.log(x)).eval({"x":2.0})-2.0)<1e-9
def test_vertcat(): assert F.vertcat([1,2],[3])==[1,2,3]
def test_sumsqr_norm(): assert F.sumsqr([3,4])==25.0 and F.norm2([3,4])==5.0
def test_matmul(): assert F.matmul([[1,2],[3,4]],[[1,0],[0,1]])==[[1.0,2.0],[3.0,4.0]]
def test_transpose(): assert F.transpose([[1,2],[3,4]])==[[1.0,3.0],[2.0,4.0]]
def test_rk4_decay():
    out=F.rk4_step(lambda s,u: [-0.5*v for v in s],[1.0],[0.0],0.1); assert abs(out[0]-0.9512294270833334)<1e-9
def test_digest(): assert len(F.expr_digest(x+1,{"x":1}))==64
def test_stamps():
    fn=F.Function("g",[x],[x+1]); fn(x=1); assert F.last_run_ordered() is True
