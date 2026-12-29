import partitionallocfield as P
def test_bucket(): assert P.bucket_for_size(1)==16 and P.bucket_for_size(17)==32 and P.bucket_for_size(65537)==131072
def test_bucket_invalid():
 try: P.bucket_for_size(0); assert False
 except ValueError: pass
def test_alloc_free():
 r=P.PartitionRoot(); h=r.allocate(20); assert r.bucket_of(h)==32 and r.free(h) and not r.free(h)
def test_partition():
 r=P.PartitionRoot(("default","fast")); h=r.allocate(8,partition="fast"); assert r.partition_of(h)=="fast"
def test_unknown_partition():
 r=P.PartitionRoot()
 try: r.allocate(8,partition="nope"); assert False
 except ValueError: pass
def test_realloc():
 r=P.PartitionRoot(); h=r.allocate(8); assert r.realloc(h,100)==h and r.bucket_of(h)==128 and r.realloc(999,8) is None
def test_stats():
 r=P.PartitionRoot(("default","fast")); r.allocate(16); r.allocate(16,partition="fast"); s=r.stats(); assert s["allocated"]==32 and s["per_partition"]=={"default":16,"fast":16}
def test_empty_partitions():
 try: P.PartitionRoot(()); assert False
 except ValueError: pass
def test_buckets_list(): assert P.BUCKETS[:3]==[16,32,64]
def test_handles_unique():
 r=P.PartitionRoot(); assert r.allocate(8)!=r.allocate(8)
def test_free_stats():
 r=P.PartitionRoot(); h=r.allocate(64); r.free(h); assert r.stats()["allocated"]==0
