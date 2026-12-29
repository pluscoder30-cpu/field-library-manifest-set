import pygit2field as P
COMMITS=[{"id":"c1","author":"amy","tree_size":100,"blobs":[10,20],"message":"one"},{"id":"c2","author":"bob","tree_size":50,"blobs":[5],"message":"two"},{"id":"c3","author":"amy","tree_size":150,"blobs":[],"message":"three"}]
DIFFS=[{"files":2,"insertions":30,"deletions":4},{"files":1,"insertions":5,"deletions":1}]
def test_commit_count(): assert P.commit_count(COMMITS)==3 and P.commit_count([])==0
def test_count_by_author(): assert P.count_by_author(COMMITS,"amy")==2
def test_total_tree(): assert P.total_tree_size(COMMITS)==300
def test_total_blob_size(): assert P.total_blob_size(COMMITS)==35
def test_total_blob_count(): assert P.total_blob_count(COMMITS)==3
def test_mean_tree(): assert P.mean_tree_size(COMMITS)==100.0 and P.mean_tree_size([])==0.0
def test_largest_tree(): assert P.largest_tree_size(COMMITS)==150 and P.largest_tree_size([])==0
def test_has_commit(): assert P.has_commit(COMMITS,"c2") is True and P.has_commit(COMMITS,"zz") is False
def test_head(): assert P.head_id(COMMITS)=="c1" and P.head_id([])==""
def test_verify_count(): assert P.verify_commit_count(COMMITS,3) is True and P.verify_commit_count(COMMITS,2) is False
def test_diff_count_totals(): assert P.diff_count(DIFFS)==2 and P.diff_totals(DIFFS)==[3,35,5]
def test_largest_diff(): assert P.largest_diff_files(DIFFS)==2 and P.largest_diff_files([])==0
def test_ordered():
    P.commit_count(COMMITS); assert P.last_call_ordered() is True
