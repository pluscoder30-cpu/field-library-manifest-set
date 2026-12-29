import taskflowfield as T
def _diamond(log):
    tf=T.Taskflow("diamond")
    a=tf.emplace(lambda: log.append("A"),"A"); b=tf.emplace(lambda: log.append("B"),"B")
    c=tf.emplace(lambda: log.append("C"),"C"); d=tf.emplace(lambda: log.append("D"),"D")
    a.precede(b,c); b.precede(d); c.precede(d)
    return tf
def test_emplace_and_count():
    tf=T.Taskflow("g"); tf.emplace(lambda: None,"x"); tf.placeholder("y")
    assert tf.task_count()==2 and tf.name=="g"
def test_precede_succeed_counts():
    tf=T.Taskflow(); a=tf.emplace(lambda: None,"a"); b=tf.emplace(lambda: None,"b")
    a.precede(b); assert a.num_successors()==1 and b.num_predecessors()==1
    c=tf.emplace(lambda: None,"c"); c.succeed(b); assert b.num_successors()==1 and c.num_predecessors()==1
def test_dump_topo_order():
    log=[]; tf=_diamond(log); assert tf.dump()==["A","B","C","D"]
def test_run_respects_order():
    log=[]; tf=_diamond(log); fut=T.Executor(4).run(tf); assert fut.wait() is True
    assert log==["A","B","C","D"]
def test_run_n():
    log=[]; tf=T.Taskflow(); tf.emplace(lambda: log.append(1),"only")
    T.Executor().run_n(tf,3).wait(); assert log==[1,1,1]
def test_executor_workers():
    assert T.Executor(4).num_workers()==4 and T.Executor().num_workers()==2
def test_dot():
    tf=T.Taskflow(); a=tf.emplace(lambda: None,"a"); b=tf.emplace(lambda: None,"b"); a.precede(b)
    d=tf.dot(); assert d.startswith("digraph Taskflow {") and '"a" -> "b";' in d and d.endswith("}")
def test_chain_order():
    log=[]; tf=T.Taskflow(); prev=None
    for i in range(5):
        t=tf.emplace(lambda i=i: log.append(i), f"t{i}")
        if prev is not None: prev.precede(t)
        prev=t
    T.Executor().run(tf).wait(); assert log==[0,1,2,3,4] and tf.dump()==["t0","t1","t2","t3","t4"]
def test_placeholder_runs_nothing():
    log=[]; tf=T.Taskflow(); p=tf.placeholder("ph"); q=tf.emplace(lambda: log.append("q"),"q")
    p.precede(q); T.Executor().run(tf).wait(); assert log==["q"]
def test_default_names():
    tf=T.Taskflow(); a=tf.emplace(lambda: None); b=tf.emplace(lambda: None)
    assert (a.name,b.name)==("task0","task1")
