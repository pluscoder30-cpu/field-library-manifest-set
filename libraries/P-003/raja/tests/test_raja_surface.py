import rajafield as R
def test_range_segment():
 s=R.RangeSegment(2,7); assert list(s)==[2,3,4,5,6] and s.size()==5
def test_stride_segment(): assert list(R.RangeStrideSegment(0,10,3))==[0,3,6,9]
def test_list_segment():
 s=R.ListSegment([5,1,5]); assert list(s)==[5,1,5] and s.indices()==[5,1,5]
def test_forall_fills():
 out=[0.0]*6; R.forall(R.seq_exec,R.RangeSegment(0,6),lambda i: out.__setitem__(i,float(i*i))); assert out==[0.,1.,4.,9.,16.,25.]
def test_forall_list_and_int_segment():
 seen=[]; R.forall(R.simd_exec,[3,1],lambda i: seen.append(i)); assert seen==[3,1]
 seen2=[]; R.forall(R.loop_exec,4,lambda i: seen2.append(i)); assert seen2==[0,1,2,3]
def test_reduce_sum_min_max():
 assert R.reduce_sum(R.seq_exec,R.RangeSegment(1,6),lambda i: float(i))==15.0
 assert R.reduce_min(R.seq_exec,5,lambda i: float(i+2))==2.0
 assert R.reduce_max(R.seq_exec,5,lambda i: float(i+2))==6.0
def test_reduce_objects():
 s=R.ReduceSum(); m=R.ReduceMin(); x=R.ReduceMax()
 for v in [3.,1.,4.]: s.add(v); m.add(v); x.add(v)
 assert s.get()==8.0 and m.get()==1.0 and x.get()==4.0
def test_scan_inclusive_exclusive():
 assert R.scan(R.seq_exec,[1.,2.,3.])==[1.,3.,6.]
 assert R.scan(R.seq_exec,[1.,2.,3.],inclusive=False)==[0.,1.,3.]
def test_indexset():
 seen=[]; R.forall_indexset(R.seq_exec,[R.RangeSegment(0,2),R.ListSegment([9])],lambda i: seen.append(i)); assert seen==[0,1,9]
def test_policies_distinct(): assert len({R.seq_exec,R.simd_exec,R.loop_exec})==3
