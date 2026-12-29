
import z3field as Z
D={"x":[0,5],"y":[0,5]}
def test_sat_simple(): assert Z.is_satisfiable(D, [["x",">=",3]]) is True
def test_unsat_contra(): assert Z.is_unsatisfiable(D, [["x",">",3],["x","<",2]]) is True
def test_not_sat_when_unsat(): assert Z.is_satisfiable({"x":[0,2]}, [["x",">",5]]) is False
def test_find_model_first(): assert Z.find_model(D, [["x",">=",3],["y","==",1]])=={"x":3,"y":1}
def test_find_model_none(): assert Z.find_model(D, [["x","==",9]]) is None
def test_count_models(): assert Z.count_models({"x":[0,2]}, [["x",">=",1]])==2
def test_count_models_pair(): assert Z.count_models(D, [["x","<","y"]])==15
def test_check_assignment_true(): assert Z.check_assignment({"x":4,"y":1}, [["x",">","y"]]) is True
def test_check_assignment_false(): assert Z.check_assignment({"x":1,"y":4}, [["x",">","y"]]) is False
def test_entails(): assert Z.entails(D, [["x",">=",3]], ["x",">=",2]) is True
def test_not_entails(): assert Z.entails(D, [["x",">=",3]], ["x",">=",4]) is False
def test_entails_vacuous(): assert Z.entails(D, [["x",">",9]], ["x","==",0]) is True
def test_model_value():
    m=Z.find_model(D, [["x","==",2]]); assert Z.model_value(m, "x")==2
def test_variable_count(): assert Z.variable_count(D)==2
def test_constraint_count(): assert Z.constraint_count([["x",">",1],["y","<",2]])==2
def test_neq(): assert Z.count_models({"x":[0,1]}, [["x","!=",0]])==1
def test_ordered():
    Z.is_satisfiable(D, [["x",">=",1]]); assert Z.last_call_ordered() is True
