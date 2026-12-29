import refcountfield as R
def test_new_count_one():
 s=R.Store(); h=s.new("v"); assert s.count(h)==1 and s.get(h)=="v" and s.is_alive(h)
def test_retain_release():
 s=R.Store(); h=s.new("v"); assert s.retain(h)==2; assert s.release(h) is False and s.count(h)==1
def test_release_to_zero_frees():
 s=R.Store(); h=s.new("v"); assert s.release(h) is True and not s.is_alive(h) and s.live_count()==0
def test_weak_upgrade_alive():
 s=R.Store(); h=s.new("v"); w=s.weak(h); assert w.is_alive() and w.upgrade()==h
def test_weak_fails_after_free():
 s=R.Store(); h=s.new("v"); w=s.weak(h); s.release(h); assert w.upgrade() is None and not w.is_alive()
def test_weak_does_not_own():
 s=R.Store(); h=s.new("v"); s.weak(h); assert s.count(h)==1
def test_set_get():
 s=R.Store(); h=s.new(1); s.set(h,42); assert s.get(h)==42
def test_transfer_keeps_count():
 s=R.Store(); h=s.new("v"); s.retain(h); h2=s.transfer(h); assert h2==h and s.count(h)==2
def test_stats():
 s=R.Store(); a=s.new("a"); b=s.new("b"); s.retain(a); s.release(a); s.release(b); st=s.stats(); assert st["retained"]==1 and st["released"]==2 and st["freed"]==1 and st["live"]==1
def test_multiple_objects_independent():
 s=R.Store(); a=s.new("a"); b=s.new("b"); s.release(a); assert not s.is_alive(a) and s.is_alive(b) and s.live_count()==1
def test_create_alias():
 s=R.Store(); h=s.create("x"); assert s.get(h)=="x"
def test_retain_after_partial_release_still_alive():
 s=R.Store(); h=s.new("v"); s.retain(h); s.retain(h); s.release(h); s.release(h); assert s.is_alive(h) and s.count(h)==1
