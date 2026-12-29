import parallelfield as p
def test_replace_all():
    assert p.replace("echo {}","/a/b.txt")== "echo /a/b.txt"
    assert p.replace("echo {/} {.}", "/a/b.txt")=="echo b.txt b"
    assert p.replace("echo {//}","/a/b.txt")=="echo /a"
    assert p.replace("echo {%} {#}","x",slot=3,job=7)=="echo 3 7"
def test_expand_order(): assert p.expand("run {} { }".replace(" { }",""),["a","b"])==["run a","run b"]
def test_expand_slots(): assert p.expand("run {%} {}",["a","b","c"],slots=2)==["run 1 a","run 2 b","run 1 c"]
def test_cross(): assert p.expand_cross("{}",["a","b"],["1","2"])==["a 1","a 2","b 1","b 2"]
def test_cross_exact(): assert p.expand("{}",["x"])==["x"]
def test_quote(): assert p.quote("a b")=="'a b'"; assert p.quote("plain")=="plain"
def test_plan(): assert p.plan_jobs(5,2)==[[0,1],[2,3],[4]]; assert p.plan_jobs(0,2)==[]
def test_run_map(): assert p.run_map(lambda x: x.upper(),["a","b"])==["A","B"]
def test_joblog(): assert p.joblog_entry(2,1,"echo hi")=={"job":2,"slot":1,"command":"echo hi","exit":0}
def test_group(): assert p.group_args([1,2,3,4,5],2)==[[1,2],[3,4],[5]]
