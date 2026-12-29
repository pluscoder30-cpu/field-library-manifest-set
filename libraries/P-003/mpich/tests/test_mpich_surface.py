import pytest, mpichfield as m

def world(n=4): return m.init_world(n)

def split_all(comm, colors, keys=None):
    keys = keys or [0] * len(colors)
    raw = [comm.split(r, c, k) for r, (c, k) in enumerate(zip(colors, keys))]
    return [res.resolve() if hasattr(res, "resolve") else res for res in raw]

def test_world_and_comm_basics():
    w = world(); c = w.comm_world
    assert m.VERSION == "4.2.3" and c.size() == 4 and c.name == "MPI_COMM_WORLD"
    assert c.rank(2) == 2 and c.group() == [0, 1, 2, 3]
    assert c.describe() == {"name": "MPI_COMM_WORLD", "size": 4, "ranks": [0, 1, 2, 3]}
    with pytest.raises(m.MPIError): c.rank(9)
    with pytest.raises(m.MPIError): m.init_world(0)

def test_comm_dup_and_compare():
    w = world(); d = w.comm_world.dup()
    assert d.describe() == {"name": "MPI_COMM_WORLD-dup", "size": 4, "ranks": [0, 1, 2, 3]}
    assert w.comm_world.compare(d) == "IDENT"
    sub = m.Communicator(w, [0, 1]); assert w.comm_world.compare(sub) == "SIMILAR"
    far = m.Communicator(w, [7, 8]); assert w.comm_world.compare(far) == "UNEQUAL"

def test_comm_split_by_color_and_key():
    w = world(); comms = split_all(w.comm_world, [0, 0, 1, 1], keys=[1, 0, 0, 0])
    assert comms[0].group() == [1, 0] and comms[0].rank(1) == 0 and comms[0].rank(0) == 1
    assert comms[2].group() == [2, 3] and comms[3].group() == [2, 3]

def test_comm_split_undefined():
    w = world(3); comms = split_all(w.comm_world, [0, -1, 0])
    assert comms[1] is None and comms[0].group() == [0, 2]

def test_send_recv_and_status():
    w = world()
    assert w.send(0, 2, [10, 20, 30], tag=7) == m.SUCCESS
    data, st = w.recv(2, source=0, tag=7)
    assert data == [10, 20, 30] and st.describe() == {"source": 0, "tag": 7, "count": 3}
    assert st.count("MPI_BYTE") == 3
    with pytest.raises(m.MPIError): st.count("MPI_DOUBLE")
    with pytest.raises(m.MPIError): w.recv(2)
    with pytest.raises(m.MPIError): w.send(0, 9, [1])
    with pytest.raises(m.MPIError): w.send(0, 1, [1], tag=-1)

def test_matching_order_and_any():
    w = world()
    w.send(1, 0, [1], tag=5); w.send(2, 0, [2], tag=5); w.send(1, 0, [3], tag=9)
    data, st = w.recv(0, source=m.ANY_SOURCE, tag=5); assert data == [1] and st.source == 1
    data, st = w.recv(0, source=2, tag=m.ANY_TAG); assert data == [2]
    assert w.probe(0).describe() == {"source": 1, "tag": 9, "count": 1}
    data, st = w.recv(0); assert data == [3] and w.pending_count() == 0 and w.probe(0) is None

def test_nonblocking():
    w = world()
    req = w.isend(3, 1, [42], tag=2); done, st = req.test(); assert done is True
    rreq = w.irecv(1, source=3, tag=2); data, st = rreq.wait()
    assert data == [42] and st.source == 3
    empty = w.irecv(1, source=0, tag=99); data, st = empty.wait(); assert data == [] and st.source == m.PROC_NULL

def test_barrier_and_bcast():
    w = world()
    assert w.barrier() == m.SUCCESS and w.barrier() == m.SUCCESS and w.barrier_count() == 2
    assert w.bcast([[1], [9, 9], [2], [3]], root=1) == [[9, 9], [9, 9], [9, 9], [9, 9]]
    with pytest.raises(m.MPIError): w.bcast([[1]], root=0)
    with pytest.raises(m.MPIError): w.bcast([[1]] * 4, root=7)

def test_reduce_ops():
    w = world(); vals = [[1, 10], [2, 20], [3, 30], [4, 40]]
    assert w.reduce(vals, "SUM", root=0) == [[10, 100], None, None, None]
    assert w.reduce(vals, "MAX", root=2)[2] == [4, 40]
    assert w.reduce(vals, "MIN", root=0)[0] == [1, 10]
    assert w.reduce(vals, "PROD", root=0)[0] == [24, 240000]
    with pytest.raises(m.MPIError): w.reduce(vals, "XOR")
    with pytest.raises(m.MPIError): w.reduce([[1], [1, 2], [1], [1]], "SUM")

def test_allreduce_and_logical_ops():
    w = world()
    assert w.allreduce([[1], [2], [3], [4]], "SUM") == [[10], [10], [10], [10]]
    assert w.allreduce([[1], [1], [0], [1]], "LAND") == [[0]] * 4
    assert w.allreduce([[0], [0], [1], [0]], "LOR") == [[1]] * 4

def test_gather_allgather_scatter():
    w = world(); vals = [[0], [1], [2], [3]]
    assert w.gather(vals, root=3)[3] == [[0], [1], [2], [3]] and w.gather(vals, root=3)[0] is None
    assert w.allgather(vals) == [[[0], [1], [2], [3]]] * 4
    root_vals = [None, [[10], [11], [12], [13]], None, None]
    assert w.scatter(root_vals, root=1) == [[10], [11], [12], [13]]

def test_scan_and_exscan():
    w = world(); vals = [[1], [2], [3], [4]]
    assert w.scan(vals, "SUM") == [[1], [3], [6], [10]]
    assert w.exscan(vals, "SUM") == [None, [1], [3], [6]]
    assert w.scan(vals, "MAX") == [[1], [2], [3], [4]]

def test_datatypes_table():
    assert m.DATATYPES == {"MPI_INT": 4, "MPI_DOUBLE": 8, "MPI_CHAR": 1, "MPI_FLOAT": 4, "MPI_BYTE": 1}
    w = world(2); w.send(0, 1, [1, 2, 3, 4, 5, 6, 7, 8])
    _, st = w.recv(1); assert st.count("MPI_INT") == 2 and st.count("MPI_DOUBLE") == 1

def test_collectives_on_subcommunicator():
    w = world(); comms = split_all(w.comm_world, [0, 0, 1, 1])
    sub = comms[0]
    assert w.allreduce([[5], [7]], "SUM", comm=sub) == [[12], [12]]
    with pytest.raises(m.MPIError): w.allreduce([[5]], "SUM", comm=sub)
