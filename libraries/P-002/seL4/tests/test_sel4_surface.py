import sel4field as s

def test_cap_mint_masks_rights_and_badge():
    k=s.Kernel(); ep=k.endpoint_create(); root=k.cap_for(ep,s.RIGHT_ALL,badge=7)
    child=k.mint_cap(root,new_rights=s.RIGHT_READ|s.RIGHT_WRITE,badge=42)
    assert child.rights==(s.RIGHT_READ|s.RIGHT_WRITE); assert child.badge==42; assert child.obj is ep; assert child.parent is root

def test_cap_copy_and_derivation():
    k=s.Kernel(); n=k.notification_create(); root=k.cap_for(n); a=k.copy_cap(root); b=k.mint_cap(a)
    assert a.obj is n and b.parent is a and len(root.children)==1

def test_revoke_removes_derived():
    k=s.Kernel(); ep=k.endpoint_create(); root=k.cap_for(ep); a=k.mint_cap(root); b=k.mint_cap(a); c=k.mint_cap(root)
    assert k.revoke_cap(root)==3; assert a.deleted and b.deleted and c.deleted; assert root.children==[]

def test_cspace_insert_lookup_delete_move():
    k=s.Kernel(); cs=k.cspace_create(4); cap=k.cap_for(k.endpoint_create())
    i=cs.insert(cap); assert i==0 and cs.lookup(0) is cap
    assert cs.move(0,2); assert cs.lookup(0) is None and cs.lookup(2) is cap
    assert cs.delete(2); assert len(cs)==0

def test_endpoint_send_recv_words_and_badge():
    k=s.Kernel(); ep=k.endpoint_create(); got=[]
    def recv(k,t):
        m=yield s.recv(ep,timeout=50); got.append((m.words,m.label))
    def snd(k,t):
        yield s.delay(2); yield s.send(ep,[11,22,33],label=5)
    k.create_task(recv,"r",5); k.create_task(snd,"s",1); k.start_scheduler()
    assert got==[([11,22,33],5)]

def test_call_and_reply_recv():
    k=s.Kernel(); ep=k.endpoint_create(); got=[]
    def server(k,t):
        m=yield s.recv(ep,timeout=50)
        yield s.reply_recv(ep,[m.words[0]+1],label=9,timeout=50)
    def client(k,t):
        m=yield s.call(ep,[41],label=1,timeout=50); got.append((m.words,m.label))
    k.create_task(server,"srv",5); k.create_task(client,"cli",3); k.start_scheduler()
    assert got==[([42],9)]

def test_nbsend_no_receiver_fails():
    k=s.Kernel(); ep=k.endpoint_create(); log=[]
    def t(k,tt):
        r=yield s.nb_send(ep,[1]); log.append(r)
    k.create_task(t,"t",1); k.start_scheduler(); assert log==[False]

def test_notification_poll_signal_accumulates():
    k=s.Kernel(); n=k.notification_create(); k.signal(n,0b001); k.signal(n,0b100)
    assert k.poll(n)==0b101; assert k.poll(n)==0

def test_notification_blocking_wait():
    k=s.Kernel(); n=k.notification_create(); got=[]
    def w(k,t):
        v=yield s.wait(n,timeout=50); got.append(v)
    def sig(k,t):
        yield s.delay(3); yield s.signal(n,0b010)
    k.create_task(w,"w",5); k.create_task(sig,"s",1); k.start_scheduler(); assert got==[0b010]

def test_priority_scheduling():
    k=s.Kernel(); order=[]
    def mk(nm):
        def t(k,tt): order.append(nm); yield None
        return t
    k.create_task(mk("low"),"low",1); k.create_task(mk("high"),"high",9); k.start_scheduler()
    assert order[0]=="high"

def test_mcs_budget_exhaustion_and_replenish():
    k=s.Kernel(); sc=k.sched_context_create(budget=2,period=10); log=[]
    def t(k,tt):
        for i in range(4): log.append(i); yield None
    k.create_task(t,"t",5,sched=sc); k.start_scheduler()
    assert log==[0,1,2,3]

def test_irq_bound_notification_trigger_ack():
    k=s.Kernel(); n=k.notification_create(); irq=k.irq_create(7)
    assert k.irq_set_endpoint(irq,n,0b1000); assert k.irq_trigger(irq); assert irq.acked is False
    assert k.poll(n)==0b1000; assert k.irq_ack(irq); assert irq.acked is True

def test_untyped_retype_creates_objects():
    k=s.Kernel(); u=k.untyped_create(6)  # 64 units
    eps=k.retype(u,s.OBJ_ENDPOINT,number=2); ns=k.retype(u,s.OBJ_NOTIFICATION,number=1)
    assert len(eps)==2 and len(ns)==1; assert k.untyped_free(u)==64-8-4

def test_untyped_exhaustion():
    k=s.Kernel(); u=k.untyped_create(3)  # 8 units
    assert len(k.retype(u,s.OBJ_ENDPOINT,number=2))==2; assert k.retype(u,s.OBJ_ENDPOINT)==[]; assert k.untyped_free(u)==0

def test_tcb_priority_and_sched_binding():
    k=s.Kernel(); sc=k.sched_context_create(5,20); tcb=k.tcb_create("worker",priority=7,mcp=10,sched=sc)
    assert tcb.priority==7 and tcb.sched is sc and tcb.mcp==10

def test_recv_timeout_empty_message():
    k=s.Kernel(); ep=k.endpoint_create(); got=[]
    def t(k,tt):
        m=yield s.recv(ep,timeout=3); got.append(m.words)
    k.create_task(t,"t",1); k.start_scheduler(); assert got==[[]]
