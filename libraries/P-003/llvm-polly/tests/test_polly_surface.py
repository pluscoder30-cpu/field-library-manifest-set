import pytest, pollyfield as pf

def dom(bounds=[(0, 2), (0, 1)]): return pf.IterationDomain("S", bounds)

def test_domain_instances_and_count():
    d = dom(); assert d.dims == 2 and d.count() == 6
    assert d.instances() == [(0,0),(0,1),(1,0),(1,1),(2,0),(2,1)]
    assert d.contains((2,1)) is True and d.contains((3,0)) is False and d.contains((0,)) is False
    assert d.describe() == {"name": "S", "bounds": [[0,2],[0,1]], "count": 6}

def test_domain_invalid():
    with pytest.raises(pf.PollyError): pf.IterationDomain("bad", [])
    with pytest.raises(pf.PollyError): pf.IterationDomain("bad", [(2, 1)])

def test_access_affine_index():
    a = pf.Access("read", "A", (2, 3), 5)
    assert a.index_at((4, 1)) == 16 and a.index_at((0, 0)) == 5
    assert a.describe() == {"kind": "read", "array": "A", "coeffs": [2,3], "const": 5}
    with pytest.raises(pf.PollyError): pf.Access("peek", "A", (1,))

def test_identity_schedule():
    s = pf.identity_schedule(2)
    assert s.apply((3, 4)) == (3, 4) and s.is_identity(2) is True
    assert pf.Schedule([((0, 1), 0), ((1, 0), 0)]).is_identity(2) is False
    with pytest.raises(pf.PollyError): pf.Schedule([])

def test_schedule_affine_with_constants():
    s = pf.Schedule([((1, 0), 0), ((0, 1), 7)])
    assert s.apply((2, 3)) == (2, 10)
    assert s.describe() == [[[1,0],0],[[0,1],7]]

def test_schedule_interchange_changes_execution_order():
    scop = pf.Scop("x"); scop.add_statement(pf.Statement("S", dom()))
    assert scop.execution_order()[:3] == [("S",(0,0)),("S",(0,1)),("S",(1,0))]
    scop.set_schedule("S", pf.identity_schedule(2).interchange(0, 1))
    assert scop.execution_order()[:3] == [("S",(0,0)),("S",(1,0)),("S",(2,0))]

def test_schedule_tile():
    s = pf.identity_schedule(1).tile(0, 2)
    assert s.apply((0,)) == (0, 0) and s.apply((3,)) == (1, 3) and s.apply((5,)) == (2, 5)
    with pytest.raises(pf.PollyError): pf.identity_schedule(1).tile(0, 0)

def test_flow_and_output_dependences():
    scop = pf.Scop(); scop.add_statement(pf.Statement("S", dom(), [pf.Access("write","A",(1,0)), pf.Access("read","A",(1,0),-1)]))
    deps = [d.describe() for d in scop.dependences()]
    flows = [d for d in deps if d["kind"] == "flow"]; outs = [d for d in deps if d["kind"] == "output"]
    assert len(flows) == 8 and len(outs) == 3
    assert flows[0] == {"kind":"flow","source":"S","sink":"S","array":"A","source-instance":[0,0],"sink-instance":[1,0],"distance":[1,0]}

def test_anti_dependence():
    d1 = pf.IterationDomain("S", [(0, 1)])
    scop = pf.Scop(); scop.add_statement(pf.Statement("S", d1, [pf.Access("read","B",(1,),1), pf.Access("write","B",(1,),0)]))
    deps = [d.describe() for d in scop.dependences()]
    assert deps == [{"kind":"anti","source":"S","sink":"S","array":"B","source-instance":[0],"sink-instance":[1],"distance":[1]}]

def test_no_dependence_on_distinct_arrays():
    d1 = pf.IterationDomain("S", [(0, 1)])
    scop = pf.Scop(); scop.add_statement(pf.Statement("S", d1, [pf.Access("write","A",(1,)), pf.Access("read","C",(1,))]))
    assert scop.dependences() == []

def test_two_statement_execution_and_dependence():
    a = pf.Statement("A", pf.IterationDomain("A", [(0, 1)]), [pf.Access("write","X",(1,))])
    b = pf.Statement("B", pf.IterationDomain("B", [(0, 1)]), [pf.Access("read","X",(1,))])
    scop = pf.Scop(); scop.add_statement(a); scop.add_statement(b)
    assert scop.statement_names() == ["A", "B"]
    assert scop.execution_order() == [("A",(0,)),("B",(0,)),("A",(1,)),("B",(1,))]
    assert [(d.kind, d.source, d.sink) for d in scop.dependences()] == [("flow","A","B"),("flow","A","B")]
    with pytest.raises(pf.PollyError): scop.add_statement(a)
    with pytest.raises(pf.PollyError): scop.get_statement("ghost")

def test_schedule_legality():
    scop = pf.Scop(); scop.add_statement(pf.Statement("S", dom(), [pf.Access("write","A",(1,0)), pf.Access("read","A",(1,0),-1)]))
    assert scop.is_schedule_legal() is True
    rev = pf.Schedule([((-1, 0), 10), ((0, 1), 0)])
    assert scop.is_schedule_legal({"S": rev}) is False

def test_scop_describe():
    scop = pf.Scop("demo"); scop.add_statement(pf.Statement("S", pf.IterationDomain("S", [(0, 0)]), [pf.Access("write","A",(1,))]))
    desc = scop.describe()
    assert desc["name"] == "demo" and desc["statements"][0]["name"] == "S"
    assert desc["schedules"] == {"S": [[[1], 0]]}

def test_version():
    assert pf.VERSION == "19.1.0"
