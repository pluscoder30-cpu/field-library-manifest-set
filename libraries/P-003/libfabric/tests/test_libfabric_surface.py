import pytest, libfabricfield as fi
def _pair():
    info=fi.getinfo(ep_type=fi.FI_EP_RDM)[0]; fab=fi.Fabric(info); dom=fi.Domain(fab, info)
    av=fi.AddressVector(dom); cq=fi.CompletionQueue(dom)
    a=fi.Endpoint(dom, info); b=fi.Endpoint(dom, info)
    for ep in (a,b): ep.bind_av(av); ep.bind_cq(cq); ep.enable(); fi.register_endpoint(ep)
    return dom,av,cq,a,b
def test_getinfo_all_and_filter():
    assert len(fi.getinfo())==2
    rdm=fi.getinfo(ep_type=fi.FI_EP_RDM); assert len(rdm)==1 and rdm[0].caps & fi.FI_ATOMICS
    msg=fi.getinfo(ep_type=fi.FI_EP_MSG); assert len(msg)==1 and not (msg[0].caps & fi.FI_ATOMICS)
    assert len(fi.getinfo(caps=fi.FI_TAGGED))==2 and fi.getinfo()[0].fabric_name=="fieldfabric"
def test_av_insert_lookup_remove():
    info=fi.getinfo()[0]; dom=fi.Domain(fi.Fabric(info), info); av=fi.AddressVector(dom)
    assert av.insert("node-a")==0 and av.insert("node-b")==1 and av.insert("node-a")==0
    assert av.lookup(1)=="node-b" and av.count()==2; av.remove(0); assert av.count()==1
def test_enable_required():
    info=fi.getinfo()[0]; dom=fi.Domain(fi.Fabric(info), info); ep=fi.Endpoint(dom, info)
    assert not ep.is_enabled()
    with pytest.raises(RuntimeError): ep.send(0, b"x")
    assert ep.enable()==0 and ep.is_enabled()
def test_send_recv_untagged():
    dom,av,cq,a,b=_pair(); assert a.send(b.address(), b"hello", context="s1")==5
    assert b.recv(context="r1")==b"hello"
def test_posted_recv_then_send():
    dom,av,cq,a,b=_pair(); assert b.recv(context="early") is None
    a.send(b.address(), b"later"); entry=cq.read(); assert entry["op"]==fi.FI_SEND
    e2=cq.read(); assert e2["op"]==fi.FI_RECV and e2["context"]=="early" and e2["len"]==5
def test_tagged_matching_by_tag():
    dom,av,cq,a,b=_pair(); a.tsend(b.address(), 7, b"seven"); a.tsend(b.address(), 9, b"nine")
    assert b.trecv(9)==b"nine" and b.trecv(7)==b"seven"
def test_fifo_order():
    dom,av,cq,a,b=_pair(); a.send(b.address(), b"one"); a.send(b.address(), b"two")
    assert b.recv()==b"one" and b.recv()==b"two"
def test_cq_send_completion():
    dom,av,cq,a,b=_pair(); a.send(b.address(), b"abc", context="ctx")
    e=cq.read(); assert e["op"]==fi.FI_SEND and e["len"]==3 and e["context"]=="ctx"
    b.recv(); e2=cq.read(); assert e2["op"]==fi.FI_RECV and e2["len"]==3
def test_memory_region():
    info=fi.getinfo()[0]; dom=fi.Domain(fi.Fabric(info), info)
    mr=fi.MemoryRegion(dom, b"data", 4, fi.FI_READ|fi.FI_WRITE)
    assert mr.length()==4 and mr.descriptor()==mr.key() and mr.descriptor()>0
def test_empty_cq_read_none():
    info=fi.getinfo()[0]; dom=fi.Domain(fi.Fabric(info), info); cq=fi.CompletionQueue(dom, 16)
    assert cq.read() is None and cq.count()==0 and cq.size==16
def test_unknown_destination():
    dom,av,cq,a,b=_pair()
    with pytest.raises(KeyError): a.send(9999, b"x")
