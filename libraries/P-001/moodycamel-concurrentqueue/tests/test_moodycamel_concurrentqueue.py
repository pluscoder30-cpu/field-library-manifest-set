
import threading
from moodycamel_concurrentqueue import ConcurrentQueue
def test_fifo_order():
    q=ConcurrentQueue(); [q.enqueue(x) for x in range(5)]
    assert [q.try_dequeue()[1] for _ in range(5)]==[0,1,2,3,4]
def test_empty_dequeue():
    q=ConcurrentQueue(); assert q.try_dequeue()==(False,None) and q.size_approx()==0
def test_bulk_roundtrip():
    q=ConcurrentQueue(); assert q.enqueue_bulk([10,20,30]); assert q.try_dequeue_bulk(2)==[10,20]; assert q.try_dequeue_bulk(10)==[30]
def test_size_approx():
    q=ConcurrentQueue(); q.enqueue_bulk(range(7)); assert q.size_approx()==7; q.try_dequeue(); assert q.size_approx()==6
def test_tokens():
    q=ConcurrentQueue(); pt=q.producer_token(); ct=q.consumer_token()
    assert q.enqueue("via-token",token=pt); assert q.try_dequeue(token=ct)==(True,"via-token")
def test_try_enqueue():
    q=ConcurrentQueue(); assert q.try_enqueue(1) and q.try_enqueue_bulk([2,3]) and q.size_approx()==3
def test_multi_producer_multi_consumer():
    q=ConcurrentQueue(); N=200
    def prod(base):
        for i in range(N): q.enqueue(base+i)
    threads=[threading.Thread(target=prod,args=(k*N,)) for k in range(4)]
    [t.start() for t in threads]; [t.join() for t in threads]
    got=[]
    def cons():
        while True:
            ok,v=q.try_dequeue()
            if not ok: break
            got.append(v)
    cts=[threading.Thread(target=cons) for _ in range(4)]
    [t.start() for t in cts]; [t.join() for t in cts]
    assert sorted(got)==list(range(4*N))
def test_interleaved():
    q=ConcurrentQueue(); q.enqueue(1); assert q.try_dequeue()==(True,1); q.enqueue(2); assert q.try_dequeue()==(True,2)
