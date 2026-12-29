import gazeffield as G
def world():
    w=G.make_world(); a=G.add_entity(w,"box",pose=(0,0,10),velocity=(1,0,0),mass=2.0); b=G.add_entity(w,"ball",pose=(3,4,10),velocity=(0,0,0),mass=1.0); return w,a,b
def test_add_and_pose():
    w,a,b=world(); assert G.entity_pose(w,a)==[0.0,0.0,10.0]
def test_step_gravity():
    w,a,b=world(); G.step_world(w,0.5); assert abs(G.entity_velocity(w,a)[2]- -4.9)<1e-9 and abs(G.entity_pose(w,a)[2]-(10-4.9*0.5))<1e-9
def test_distance():
    w,a,b=world(); assert abs(G.distance(w,a,b)-5.0)<1e-9
def test_momentum():
    w,a,b=world(); assert G.momentum(w)==[2.0,0.0,0.0]
def test_kinetic_energy():
    w,a,b=world(); assert abs(G.kinetic_energy(w)-1.0)<1e-9
def test_centre_of_mass():
    w,a,b=world(); com=G.centre_of_mass(w); assert abs(com[0]-1.0)<1e-9 and abs(com[2]-10.0)<1e-9
def test_aabb():
    lo,hi=G.aabb([[1,2,3],[-1,5,0]]); assert lo==[-1.0,2.0,0.0] and hi==[1.0,5.0,3.0]
def test_stats():
    w,a,b=world(); s=G.world_stats(w); assert s["entities"]==2 and abs(s["total_mass"]-3.0)<1e-9
def test_call_stamps_ordered():
    w,a,b=world(); G.step_world(w,0.1); assert G.last_call_ordered() is True
