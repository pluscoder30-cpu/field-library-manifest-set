import faissfield as F
def mk():
    idx=F.IndexFlatL2(2); idx.add([[0,0],[1,0],[0,10],[10,10]]); return idx
def test_ntotal(): assert mk().ntotal==4
def test_search_l2():
    D,I=mk().search([[0,0]],2); assert I==[[0,1]] and D[0][0]==0.0
def test_search_k3():
    D,I=mk().search([[10,10]],1); assert I==[[3]]
def test_ip():
    idx=F.IndexFlatIP(2); idx.add([[1,0],[0,1]]); D,I=idx.search([[1,0]],1); assert I==[[0]] and abs(D[0][0]-1.0)<1e-9
def test_reconstruct(): assert mk().reconstruct(2)==[0.0,10.0]
def test_reset():
    idx=mk(); idx.reset(); assert idx.ntotal==0
def test_l2(): assert F.l2_sq([0,0],[3,4])==25.0
def test_inner(): assert F.inner([1,2],[3,4])==11.0
def test_kmeans():
    c=F.kmeans([[0,0],[0,1],[10,10],[10,11]],2); assert abs(c[0][0])<1.0 and abs(c[1][0]-10.0)<1e-9
def test_multi_query():
    D,I=mk().search([[0,0],[10,10]],1); assert I==[[0],[3]]
def test_digest(): assert len(F.index_digest(mk()))==64
def test_stamps():
    idx=mk(); assert F.last_run_ordered() is True
