import vmtranslationfield as V
PS=V.PAGE_SIZE
def test_map_translate_offset():
 a=V.AddressSpace(); a.map(0,3*PS,read=True); assert a.translate(123)==3*PS+123
def test_translate_page_start():
 a=V.AddressSpace(); a.map(2*PS,5*PS,read=True); assert a.translate(2*PS)==5*PS
def test_tlb_hit_second():
 a=V.AddressSpace(); a.map(0,PS,read=True); a.translate(0); a.translate(10); st=a.tlb_stats(); assert st["misses"]==1 and st["hits"]==1
def test_tlb_eviction():
 a=V.AddressSpace(tlb_entries=2)
 for i in range(3): a.map(i*PS,(10+i)*PS,read=True)
 a.translate(0); a.translate(PS); a.translate(2*PS); assert a.tlb_stats()["evictions"]==1; a.translate(0); assert a.tlb_stats()["misses"]==4
def test_fault_unmapped():
 a=V.AddressSpace()
 try:
  a.translate(0); assert False
 except V.PageFault as e: assert e.reason=="not mapped" and a.tlb_stats()["faults"]==1
def test_protection_write_denied():
 a=V.AddressSpace(); a.map(0,PS,read=True,write=False); assert a.translate(0,"read")==PS
 try:
  a.translate(0,"write"); assert False
 except V.PageFault as e: assert "protection" in e.reason
def test_protection_write_allowed():
 a=V.AddressSpace(); a.map(0,PS,read=True,write=True); assert a.translate(4,"write")==PS+4
def test_execute_perm():
 a=V.AddressSpace(); a.map(0,PS,read=True,execute=True); assert a.translate(0,"execute")==PS; assert a.protection(0)=={"read":True,"write":False,"execute":True}
def test_unmap_faults():
 a=V.AddressSpace(); a.map(0,PS,read=True); a.translate(0); assert a.unmap(0) is True and a.unmap(0) is False
 try:
  a.translate(0); assert False
 except V.PageFault: pass
def test_remap_updates():
 a=V.AddressSpace(); a.map(0,PS,read=True); assert a.translate(0)==PS; a.map(0,2*PS,read=True); assert a.translate(0)==2*PS
def test_alignment_guard():
 a=V.AddressSpace()
 try:
  a.map(1,PS); assert False
 except ValueError: pass
def test_counts_and_flush():
 a=V.AddressSpace(); a.map(0,PS,read=True); a.map(PS,2*PS,read=True); assert a.entry_count()==2 and a.is_mapped(PS) is True; a.translate(0); a.flush_tlb(); assert a.tlb_stats()["entries"]==0; a.translate(0); assert a.tlb_stats()["misses"]==2
