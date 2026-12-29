import pygcfield as G
def test_enable_disable():
 c=G.Collector(); assert c.isenabled(); c.disable(); assert not c.isenabled(); c.enable(); assert c.isenabled()
def test_thresholds():
 c=G.Collector(); assert c.get_threshold()==(700,10,10); c.set_threshold(100,5,5); assert c.get_threshold()==(100,5,5)
def test_track_and_counts():
 c=G.Collector(); a=c.track("a"); assert c.is_tracked(a) and c.get_count()[0]==1 and c.get(a)=="a"
def test_cycle_collected():
 c=G.Collector(); a=c.track("a"); b=c.track("b",refs=[a]); c.set_ref(a,b); assert c.collect()==2
def test_rooted_cycle_survives():
 c=G.Collector(); a=c.track("a"); b=c.track("b",refs=[a]); c.set_ref(a,b); c.add_root(a); assert c.collect()==0 and c.get_objects()==[a,b]
def test_reachable_chain_survives():
 c=G.Collector(); a=c.track("a",root=True); b=c.track("b",refs=[]); c.set_ref(a,b); assert c.collect()==0
def test_finalizer_goes_to_garbage():
 c=G.Collector(); c.track("doomed",finalizer=True); assert c.collect()==0 and c.garbage==["doomed"]
def test_stats():
 c=G.Collector(); c.track("x"); c.collect(); s=c.get_stats(); assert s[2]["collections"]==1 and s[2]["collected"]==1
def test_callbacks():
 seen=[]; c=G.Collector(); c.callbacks.append(lambda ph,info: seen.append(ph)); c.collect(); assert seen==["start","stop"]
def test_freeze():
 c=G.Collector(); a=c.track("a"); c.freeze(); assert c.get_freeze_count()==1 and c.collect()==0; c.unfreeze(); assert c.get_freeze_count()==0 and c.collect()==1
def test_untrack():
 c=G.Collector(); a=c.track("a"); c.untrack(a); assert not c.is_tracked(a)
def test_referents_and_generations():
 c=G.Collector(); a=c.track("a",root=True); b=c.track("b"); c.set_ref(a,b); assert c.get_referents(a)==[b]; c.collect(); assert c.get_objects(1)==[a,b]
