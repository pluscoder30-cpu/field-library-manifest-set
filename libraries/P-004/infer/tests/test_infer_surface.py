import inferfield as I
def test_add_and_count():
 r=I.Report(); assert r.add_issue("NullDereference","a.c",10); assert r.count()==1
def test_dedup():
 r=I.Report(); r.add_issue("ResourceLeak","a.c",5); assert not r.add_issue("ResourceLeak","a.c",5) and r.count()==1
def test_unknown_check_and_severity():
 r=I.Report()
 for bad in (lambda: r.add_issue("Nope","a.c",1), lambda: r.add_issue("DeadStore","a.c",1,severity="LOW")):
  try: bad(); assert False
  except ValueError: pass
def test_sorting():
 r=I.Report(); r.add_issue("DeadStore","b.c",3); r.add_issue("NullDereference","a.c",9); r.add_issue("ResourceLeak","a.c",2)
 iss=r.issues(); assert [(i["file"],i["line"]) for i in iss]==[("a.c",2),("a.c",9),("b.c",3)]
def test_summary():
 r=I.Report(); r.add_issue("NullDereference","a.c",1); r.add_issue("NullDereference","a.c",2,severity="WARNING"); r.add_issue("DeadStore","b.c",1)
 s=r.summary(); assert s["total"]==3 and s["by_severity"]=={"ERROR":2,"WARNING":1} and s["by_check"]=={"NullDereference":2,"DeadStore":1}
def test_exit_code():
 r=I.Report(); assert r.exit_code()==0; r.add_issue("DeadStore","a.c",1,severity="WARNING"); assert r.exit_code()==0; r.add_issue("DeadStore","a.c",2); assert r.exit_code()==1
def test_filter():
 r=I.Report(); r.add_issue("NullDereference","a.c",1); r.add_issue("DeadStore","a.c",2,severity="WARNING")
 assert len(r.filter(severity="WARNING"))==1 and len(r.filter(check="NullDereference"))==1 and len(r.filter())==2
def test_analyzer_flow():
 a=I.Analyzer(); a.add_file("a.c"); a.add_file("b.c"); n=a.run_check("RaceCondition",[{"file":"a.c","line":7},{"file":"b.c","line":8,"severity":"WARNING"}])
 assert n==2 and a.files()==["a.c","b.c"] and a.checks_run()==["RaceCondition"] and a.summary()["total"]==2
def test_analyzer_unknown_check():
 a=I.Analyzer()
 try: a.run_check("Nope",[]); assert False
 except ValueError: pass
def test_issue_fields():
 r=I.Report(); r.add_issue("BufferOverrun","x.c",42,message="overflow"); i=r.issues()[0]
 assert i=={"bug_type":"BufferOverrun","file":"x.c","line":42,"severity":"ERROR","message":"overflow"}
def test_checks_constant(): assert "NullDereference" in I.CHECKS and I.VERSION=="1.3.0"
