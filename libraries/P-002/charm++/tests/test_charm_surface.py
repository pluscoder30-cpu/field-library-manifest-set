import pytest, charmfield as cf

def test_chare_creation_and_entry_invocation():
    rt = cf.CharmRuntime(num_pes=4)
    seen = []
    rt.register_entry("main", "hello", lambda el, msg: seen.append(msg.payload.decode()))
    main = rt.create_chare("main")
    assert main.kind == "main" and main.index is None
    seq = main.send("hello", "world")
    assert seq == 0 and rt.pending() == 1 and seen == []   # asynchronous: not yet delivered
    assert rt.run_until_idle() == 1
    assert seen == ["world"] and rt.pending() == 0
    assert rt.total_messages == 1 and rt.total_bytes == 5

def test_message_bookkeeping_and_sizes():
    rt = cf.CharmRuntime()
    c = rt.create_chare("c")
    m = cf.Message(b"abcd")
    assert m.size == 4 and m.payload == b"abcd"
    c.send("e", m); c.send("e", "xy")
    assert m.seq == 0 and rt.total_messages == 2 and rt.total_bytes == 6
    rt.run_until_idle()
    el = c.element()
    assert [p for (_e, p, _v) in el.inbox] == [b"abcd", b"xy"]
    assert el.msgs_received == 2

def test_array_index_space_1d_and_2d():
    rt = cf.CharmRuntime(num_pes=4)
    a = rt.create_array("worker", 6)
    assert a.ndim == 1 and a.size == 6 and a.dims == (6,)
    assert a.indices() == [(i,) for i in range(6)]
    assert [a[i].pe for i in range(6)] == [0, 1, 2, 3, 0, 1]   # round-robin over PEs
    b = rt.create_array("grid", (2, 3))
    assert b.ndim == 2 and b.size == 6
    assert b.indices() == [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]
    assert b[(1, 2)].index == (1, 2)
    with pytest.raises(cf.CharmError):
        a[6]
    with pytest.raises(cf.CharmError):
        b[(2, 0)]

def test_entry_invocation_ordering_is_send_order():
    rt = cf.CharmRuntime()
    a = rt.create_array("w", 3)
    a[0].send("step", "one"); a[1].send("step", "x"); a[0].send("step", "two"); a[0].send("step", "three")
    rt.run_until_idle()
    el = a.element(0)
    assert [p.decode() for (_e, p, _v) in el.inbox] == ["one", "two", "three"]
    assert [(k, i, e) for (k, i, e, _p, _v) in rt.delivery_log] == [
        ("w", (0,), "step"), ("w", (1,), "step"), ("w", (0,), "step"), ("w", (0,), "step")]

def test_handler_dispatch_and_state():
    rt = cf.CharmRuntime()
    def accumulate(el, msg):
        el.state["total"] = el.state.get("total", 0) + int(msg.payload.decode())
    rt.register_entry("acc", "add", accumulate)
    a = rt.create_array("acc", 2)
    a[1].send("add", "5"); a[1].send("add", "7"); a[0].send("add", "1")
    rt.run_until_idle()
    assert a.element(1).state["total"] == 12 and a.element(0).state["total"] == 1
    assert a.element(1).inbox == []   # handled entries do not fall through to the inbox

def test_broadcast_reaches_every_element():
    rt = cf.CharmRuntime()
    a = rt.create_array("w", 4)
    seqs = a.broadcast("ping", "p")
    assert seqs == [0, 1, 2, 3]
    assert rt.run_until_idle() == 4
    for i in range(4):
        assert [p for (_e, p, _v) in a.element(i).inbox] == [b"p"]

def test_reduction_sum_across_array_to_callback():
    rt = cf.CharmRuntime()
    main = rt.create_chare("main")
    a = rt.create_array("w", 4)
    for i in range(4):
        a[i].contribute(i + 1, "sum", main, "reduced")
        if i < 3:
            assert rt.pending_reductions() == 1 and rt.pending() == 0  # no callback before all contribute
    assert rt.pending_reductions() == 0 and rt.pending() == 1
    rt.run_until_idle()
    assert main.element().inbox == [("reduced", b"", 10)]

def test_reduction_max_min_count_and_bad_reducer():
    rt = cf.CharmRuntime()
    main = rt.create_chare("main")
    a = rt.create_array("w", 3)
    for i, v in enumerate([4, 9, 2]):
        a[i].contribute(v, "max", main, "got_max")
    b = rt.create_array("u", 3)
    for i, v in enumerate([4, 9, 2]):
        b[i].contribute(v, "min", main, "got_min")
    c = rt.create_array("v", 3)
    for i in range(3):
        c[i].contribute(0, "count", main, "got_count")
    rt.run_until_idle()
    got = {e: v for (e, _p, v) in main.element().inbox}
    assert got == {"got_max": 9, "got_min": 2, "got_count": 3}
    with pytest.raises(cf.CharmError):
        a[0].contribute(1, "bogus", main, "x")
    with pytest.raises(cf.CharmError):
        a[0].contribute(1, "sum", main, "dup"); a[0].contribute(2, "sum", main, "dup")

def test_group_surface_one_per_pe_and_broadcast():
    rt = cf.CharmRuntime(num_pes=4)
    g = rt.create_group("svc")
    assert g.size == 4 and g.indices() == [0, 1, 2, 3]
    assert [g[i].pe for i in range(4)] == [0, 1, 2, 3]
    g.broadcast("tick", "t")
    rt.run_until_idle()
    for i in range(4):
        assert [p for (_e, p, _v) in g.element(i).inbox] == [b"t"]
    with pytest.raises(cf.CharmError):
        g[4]

def test_nodegroup_surface_one_per_node():
    rt = cf.CharmRuntime(num_pes=4, num_nodes=2)
    ng = rt.create_nodegroup("nsvc")
    assert ng.size == 2 and ng.indices() == [0, 1]
    ng[1].send("hello", "n1")
    rt.run_until_idle()
    assert [p for (_e, p, _v) in ng.element(1).inbox] == [b"n1"]
    assert ng.element(0).inbox == []

def test_load_balancing_bookkeeping_and_migration_plan():
    rt = cf.CharmRuntime(num_pes=4)
    a = rt.create_array("w", 4)   # elements on PEs 0,1,2,3
    a[0].set_load(10.0); a[1].set_load(1.0); a[2].set_load(1.0); a[3].set_load(1.0)
    assert rt.pe_loads() == {0: 10.0, 1: 1.0, 2: 1.0, 3: 1.0}
    plan = rt.plan_migration(5.0)
    assert plan == [{"kind": "w", "index": (0,), "from_pe": 0, "to_pe": 1, "load": 10.0}]
    applied = rt.apply_migration(plan)
    assert applied == plan and a[0].pe == 1 and a.element(0).migrations == 1
    assert rt.pe_loads() == {0: 0.0, 1: 11.0, 2: 1.0, 3: 1.0}
    stats = {(r["kind"], r["index"]): r for r in rt.lb_stats()}
    assert stats[("w", (0,))]["migrations"] == 1 and stats[("w", (0,))]["load"] == 10.0
    assert [ (m["index"], m["from_pe"], m["to_pe"]) for m in rt.migration_log ] == [((0,), 0, 1)]

def test_chained_sends_from_handler_run_until_idle():
    rt = cf.CharmRuntime()
    a = rt.create_array("relay", 2)
    def forward(el, msg):
        if el.index == (0,):
            a[1].send("got", msg.payload)
        else:
            el.inbox.append(("got", msg.payload, None))
    rt.register_entry("relay", "go", forward)
    rt.register_entry("relay", "got", forward)
    a[0].send("go", "chain")
    assert rt.run_until_idle() == 2
    assert a.element(1).inbox == [("got", b"chain", None)]
    assert rt.total_messages == 2
