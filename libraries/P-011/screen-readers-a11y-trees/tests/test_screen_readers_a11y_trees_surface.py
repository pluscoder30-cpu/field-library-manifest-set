
import a11ytreefield as T
N=[[0,1,4],[1,2,5],[1,3,0],[2,2,6],[2,4,3]]
def test_count(): assert T.node_count(N)==5 and T.node_count([])==0
def test_depth(): assert T.tree_depth(N)==2 and T.tree_depth([])==0
def test_by_role(): assert T.count_by_role(N,2)==2
def test_traversal(): assert T.traversal_order(N)==[1,2,3,2,4]
def test_names(): assert T.total_name_length(N)==18
def test_mean_depth(): assert T.mean_depth(N)==1 and T.mean_depth([])==0
def test_deepest(): assert T.deepest_index(N)==3
def test_has(): assert T.has_role(N,4) is True and T.has_role(N,9) is False
def test_accessible(): assert T.accessible_count(N)==4
def test_named_at_depth(): assert T.named_at_depth(N,2)==9
def test_ordered():
    T.node_count(N); assert T.last_call_ordered() is True
