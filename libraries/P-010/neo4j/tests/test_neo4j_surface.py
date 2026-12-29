
import neo4jfield as N
G={"nodes":[[1,"Person",{"age":30}],[2,"Person",{"age":40}],[3,"City",{"pop":100}],[4,"City",{"pop":300}]],
   "edges":[[1,3,"LIVES_IN"],[2,3,"LIVES_IN"],[1,2,"KNOWS"],[3,4,"NEAR"]]}
def test_node_count(): assert N.node_count(G)==4
def test_edge_count(): assert N.edge_count(G)==4
def test_out_degree(): assert N.out_degree(G,1)==2
def test_in_degree(): assert N.in_degree(G,3)==2
def test_degree(): assert N.degree(G,3)==3
def test_neighbors(): assert N.neighbors(G,1)==[2,3]
def test_shortest_path(): assert N.shortest_path_length(G,2,4)==2
def test_shortest_same(): assert N.shortest_path_length(G,1,1)==0
def test_shortest_none(): assert N.shortest_path_length(G,4,1)==-1
def test_reachable(): assert N.reachable_count(G,1)==3
def test_property_sum(): assert N.property_sum(G,"pop")==400
def test_property_mean(): assert N.property_mean(G,"age")==35.0
def test_label_count(): assert N.label_count(G,"City")==2
def test_edge_type_count(): assert N.edge_type_count(G,"LIVES_IN")==2
def test_max_degree(): assert N.max_degree(G)==3
def test_has_edge(): assert N.has_edge(G,1,2) is True and N.has_edge(G,2,1) is False
def test_ordered():
    N.node_count(G); assert N.last_call_ordered() is True
