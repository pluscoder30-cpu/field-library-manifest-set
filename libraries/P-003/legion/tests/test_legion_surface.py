import legionfield as lg
def _rt_region(n=(4,3)):
    rt=lg.Runtime(); ispace=rt.create_index_space(n); fs=rt.create_field_space()
    fid=fs.allocate_field("val"); return rt,ispace,fs,fid,rt.create_logical_region(ispace,fs)
def test_index_space():
    rt=lg.Runtime(); s=rt.create_index_space((4,3))
    assert s.size()==12 and s.extents()==(4,3) and s.contains((3,2)) and not s.contains((4,0)) and len(s.points())==12
def test_field_space():
    fs=lg.FieldSpace(); a=fs.allocate_field("x"); b=fs.allocate_field("y",4)
    assert (a,b)==(0,1) and fs.field_id("y")==1 and fs.field_name(0)=="x" and fs.num_fields()==2
def test_region_accessor_rw():
    rt,ispace,fs,fid,r=_rt_region()
    acc=lg.region_accessor(r,fid,lg.READ_WRITE); acc.write((1,2),42.0)
    assert acc.read((1,2))==42.0 and acc.read((0,0))==0.0 and acc.privilege==lg.READ_WRITE
def test_region_defaults_and_live_count():
    rt,ispace,fs,fid,r=_rt_region((2,2))
    assert rt.num_live_regions()==1
    acc=lg.region_accessor(r,fid); assert all(acc.read(p)==0.0 for p in ispace.points())
    rt.destroy_logical_region(r); assert rt.num_live_regions()==0
def test_equal_partition_covers_disjoint():
    rt,ispace,fs,fid,r=_rt_region((6,2))
    part=rt.equal_partition(r,3); assert part.num_subregions()==3 and part.colors()==[0,1,2]
    allpts=[]
    for c in part.colors():
        sub=part.get_subregion(c); assert sub.size()==4; allpts+=sub.points()
    assert sorted(allpts)==sorted(ispace.points())
def test_partition_write_read_through():
    rt,ispace,fs,fid,r=_rt_region((4,))
    part=rt.equal_partition(r,2); part.get_subregion(0).write(fid,(0,),3.0)
    assert lg.region_accessor(r,fid).read((0,))==3.0 and part.get_subregion(0).read(fid,(0,))==3.0
def test_task_launch_future():
    rt=lg.Runtime(); tid=rt.register_task("add", lambda a,b: a+b)
    assert rt.task_name(tid)=="add" and rt.launch(tid,2.0,3.0).get_result()==5.0
def test_task_ids_sequential():
    rt=lg.Runtime(); a=rt.register_task("a", lambda: 1); b=rt.register_task("b", lambda: 2)
    assert (a,b)==(1,2) and rt.launch(b).get_result()==2
def test_task_on_region():
    rt,ispace,fs,fid,r=_rt_region((3,))
    def fill(region):
        acc=lg.region_accessor(region,fid)
        for p in region.index_space().points(): acc.write(p, 7.0)
        return acc.read((2,))
    tid=rt.register_task("fill", fill); assert rt.launch(tid, r).get_result()==7.0
def test_copy_between_regions():
    rt,ispace,fs,fid,src=_rt_region((3,)); dst=rt.create_logical_region(ispace,fs)
    lg.region_accessor(src,fid).write((1,),9.0); rt.copy(src,fid,dst,fid)
    assert lg.region_accessor(dst,fid).read((1,))==9.0
def test_privilege_constants():
    assert lg.READ_ONLY!=lg.READ_WRITE and lg.EXCLUSIVE!=lg.ATOMIC
