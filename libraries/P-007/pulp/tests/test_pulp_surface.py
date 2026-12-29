import pulpfield as F
def mk():
    x=F.LpVariable("x",lowBound=0); y=F.LpVariable("y",lowBound=0)
    p=F.LpProblem("t",F.LpMinimize); p+=3*x+2*y; p+=x+y>=4; p+=x<=3; return p,x,y
def test_solve_min():
    p,x,y=mk(); assert p.solve()=="Optimal"; assert abs(p.objective_value()-8.0)<1e-6
def test_var_value():
    p,x,y=mk(); p.solve(); assert abs(x.value()+y.value()-4.0)<1e-6
def test_max():
    x=F.LpVariable("x",lowBound=0,upBound=5); p=F.LpProblem("m",F.LpMaximize); p+=x; p+=x<=3; assert p.solve()=="Optimal" and abs(x.value()-3.0)<1e-6
def test_infeasible():
    x=F.LpVariable("x",lowBound=0); p=F.LpProblem("i",F.LpMinimize); p+=x; p+=x>=5; p+=x<=1; assert p.solve()=="Infeasible"
def test_binary():
    x=F.LpVariable("x",cat="Binary"); y=F.LpVariable("y",cat="Binary"); p=F.LpProblem("b",F.LpMaximize); p+=3*x+5*y; p+=x+y<=1; p.solve(); assert abs(p.objective_value()-5.0)<1e-6
def test_lpsum():
    x=F.LpVariable("x",lowBound=0); y=F.LpVariable("y",lowBound=0); e=F.lpSum([x,2*y]); assert e.coeffs=={"x":1.0,"y":2.0}
def test_lpdot():
    x=F.LpVariable("x"); y=F.LpVariable("y"); e=F.lpDot([2,3],[x,y]); assert e.coeffs["y"]==3.0
def test_expr_arith():
    x=F.LpVariable("x"); e=(x+2)*3; assert e.coeffs["x"]==3.0 and e.const==6.0
def test_eq_constraint():
    x=F.LpVariable("x",lowBound=0); p=F.LpProblem("e",F.LpMinimize); p+=x; p+=x==2; p.solve(); assert abs(x.value()-2.0)<1e-6
def test_digest(): assert len(F.problem_digest(mk()[0]))==64
def test_stamps():
    p,x,y=mk(); p.solve(); assert F.last_run_ordered() is True
def test_two_constraints():
    x=F.LpVariable("x",lowBound=0); y=F.LpVariable("y",lowBound=0); p=F.LpProblem("t2",F.LpMinimize); p+=x+y; p+=x>=1; p+=y>=2; p.solve(); assert abs(p.objective_value()-3.0)<1e-6
