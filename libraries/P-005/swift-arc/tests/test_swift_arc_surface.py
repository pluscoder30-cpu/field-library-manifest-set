import swiftarcfield as A
def test_create_count_one():
 r=A.Runtime(); h=r.create("x"); assert r.strong_count(h)==1 and r.get(h)=="x" and r.is_alive(h)
def test_retain_release():
 r=A.Runtime(); h=r.create("x"); assert r.retain(h)==2; assert r.release(h) is False; assert r.strong_count(h)==1
def test_deinit_at_zero():
 r=A.Runtime(); h=r.create("gone"); assert r.release(h) is True; assert r.is_alive(h) is False and r.deinit_log()==["gone"]
def test_deinit_order():
 r=A.Runtime(); a=r.create("a"); b=r.create("b"); r.release(b); r.release(a); assert r.deinit_log()==["b","a"]
def test_weak_zeroes():
 r=A.Runtime(); h=r.create("w"); w=r.weak_ref(h); assert w.get()=="w"; r.release(h); assert w.get() is None and w.is_alive() is False
def test_weak_count():
 r=A.Runtime(); h=r.create("w"); w1=r.weak_ref(h); w2=r.weak_ref(h); assert r.weak_count(h)==2; w1.close(); assert r.weak_count(h)==1
def test_unowned_alive():
 r=A.Runtime(); h=r.create("u"); u=r.unowned_ref(h); assert u.get()=="u"
def test_unowned_traps():
 r=A.Runtime(); h=r.create("u"); u=r.unowned_ref(h); r.release(h)
 try:
  u.get(); assert False
 except A.UnownedTrap: pass
def test_release_dead_raises():
 r=A.Runtime(); h=r.create("x"); r.release(h)
 try:
  r.release(h); assert False
 except RuntimeError: pass
def test_retain_dead_raises():
 r=A.Runtime(); h=r.create("x"); r.release(h)
 try:
  r.retain(h); assert False
 except RuntimeError: pass
def test_stats():
 r=A.Runtime(); a=r.create(1); b=r.create(2); r.retain(a); r.release(a); r.release(b); st=r.stats(); assert st=={"created":2,"retains":1,"releases":2,"deinited":1,"live":1}
def test_strong_count_after_deinit():
 r=A.Runtime(); h=r.create("x"); r.release(h); assert r.strong_count(h)==0
