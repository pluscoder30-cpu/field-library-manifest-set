import hashchainedrecordsfield as H
def test_hash_deterministic(): assert H.record_hash("abc",0)==H.record_hash("abc",0)
def test_hash_depends_on_prev(): assert H.record_hash("abc",0)!=H.record_hash("abc",5)
def test_hash_depends_on_payload(): assert H.record_hash("abc",0)!=H.record_hash("abd",0)
def test_build_links():
    c=H.build_chain(["a","b"]); assert c[0]["prev"]==0 and c[1]["prev"]==c[0]["hash"]
def test_verify_ok(): assert H.verify_chain(H.build_chain(["x","y","z"])) is True
def test_verify_empty(): assert H.verify_chain([]) is True and H.tamper_index([])==-1
def test_tamper_detected():
    c=H.build_chain(["x","y","z"]); c[1]["payload"]="Y"; assert H.verify_chain(c) is False and H.tamper_index(c)==1
def test_tamper_none(): assert H.tamper_index(H.build_chain(["x","y"]))==-1
def test_length(): assert H.chain_length(H.build_chain(["a","b","c"]))==3
def test_head(): 
    c=H.build_chain(["a","b"]); assert H.head_hash(c)==c[-1]["hash"] and H.head_hash([])==0
def test_total_length(): assert H.total_payload_length(H.build_chain(["ab","cde"]))==5
def test_count_and_sum():
    c=H.build_chain(["a","a","b"]); assert H.count_payload(c,"a")==2 and H.chain_hash_sum(c)==sum(r["hash"] for r in c)
def test_ordered():
    H.build_chain(["a"]); assert H.last_call_ordered() is True
