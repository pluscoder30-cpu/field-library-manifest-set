
"""Documented-surface battery for asyncio's core surface.

One battery, run on both builds: the upstream side (the real stdlib
asyncio, through the asynciofield facade) and the converted side
(asynciofield in field form). The surface named here: the event loop
(call_soon / call_later / call_at, run_until_complete), Task/Future
lifecycle, Lock / Event / Semaphore / Queue, timeout / timeout_at,
and gather / wait / shield.
"""
import asynciofield as af


def run(loop, coro):
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


# ------------------------------------------------------------- event loop
def test_call_soon_fifo_order():
    loop = af.new_event_loop()
    order = []
    loop.call_soon(order.append, "a")
    loop.call_soon(order.append, "b")
    loop.call_soon(order.append, "c")

    async def main():
        await af.sleep(0.02)
    run(loop, main())
    assert order == ["a", "b", "c"]


def test_call_later_fires_in_due_order():
    loop = af.new_event_loop()
    order = []
    loop.call_later(0.03, order.append, "late")
    loop.call_later(0.01, order.append, "early")
    loop.call_later(0.02, order.append, "mid")

    async def main():
        await af.sleep(0.05)
    run(loop, main())
    assert order == ["early", "mid", "late"]


def test_call_at_fires_in_due_order():
    loop = af.new_event_loop()
    order = []
    start = loop.time()
    loop.call_at(start + 0.03, order.append, "late")
    loop.call_at(start + 0.01, order.append, "early")

    async def main():
        await af.sleep(0.05)
    run(loop, main())
    assert order == ["early", "late"]
    assert loop.time() >= start


def test_handle_cancel_prevents_callback():
    loop = af.new_event_loop()
    order = []
    handle = loop.call_later(0.01, order.append, "never")
    handle.cancel()
    loop.call_later(0.01, order.append, "kept")

    async def main():
        await af.sleep(0.03)
    run(loop, main())
    assert order == ["kept"]


def test_run_until_complete_returns_value():
    loop = af.new_event_loop()

    async def main():
        await af.sleep(0.01)
        return 99
    assert run(loop, main()) == 99


# ------------------------------------------------------------ future/task
def test_future_result_and_done_callback():
    loop = af.new_event_loop()
    fut = loop.create_future()
    seen = []
    fut.add_done_callback(lambda f: seen.append(f.result()))
    fut.set_result(5)
    assert fut.done() and not fut.cancelled()
    assert fut.result() == 5

    async def main():
        await af.sleep(0.01)
    run(loop, main())
    assert seen == [5]


def test_future_exception_surfaces():
    loop = af.new_event_loop()
    fut = loop.create_future()
    fut.set_exception(ValueError("boom"))
    assert fut.done()
    assert isinstance(fut.exception(), ValueError)
    try:
        fut.result()
        raise AssertionError("result() should raise the exception")
    except ValueError:
        pass
    loop.close()


def test_task_result_and_done_callback():
    loop = af.new_event_loop()
    seen = []

    async def job():
        await af.sleep(0.01)
        return 7

    async def main():
        task = loop.create_task(job())
        task.add_done_callback(lambda t: seen.append(t.result()))
        value = await task
        await af.sleep(0.01)
        return value
    assert run(loop, main()) == 7
    assert seen == [7]


def test_task_exception_surfaces():
    loop = af.new_event_loop()

    async def job():
        await af.sleep(0.01)
        raise KeyError("nope")

    async def main():
        task = loop.create_task(job())
        try:
            await task
            raise AssertionError("await should raise")
        except KeyError:
            pass
        assert task.done()
        assert isinstance(task.exception(), KeyError)
    run(loop, main())


def test_task_cancellation():
    loop = af.new_event_loop()

    async def job():
        await af.sleep(10)
        return "unreached"

    async def main():
        task = loop.create_task(job())
        await af.sleep(0.01)
        assert task.cancel()
        try:
            await task
            raise AssertionError("await should raise CancelledError")
        except af.CancelledError:
            pass
        assert task.cancelled()
    run(loop, main())


def test_sleep_orders_tasks_by_delay():
    loop = af.new_event_loop()
    order = []

    async def nap(name, delay):
        await af.sleep(delay)
        order.append(name)

    async def main():
        await af.gather(nap("c", 0.03), nap("a", 0.01), nap("b", 0.02))
    run(loop, main())
    assert order == ["a", "b", "c"]


# ---------------------------------------------------------- synchronization
def test_lock_mutual_exclusion_order():
    loop = af.new_event_loop()
    seq = []

    async def worker(name, lock, hold):
        async with lock:
            seq.append(f"{name}-in")
            await af.sleep(hold)
            seq.append(f"{name}-out")

    async def main():
        lock = af.Lock()
        await af.gather(worker("a", lock, 0.02), worker("b", lock, 0.01))
    run(loop, main())
    assert seq == ["a-in", "a-out", "b-in", "b-out"]


def test_event_wait_and_set():
    loop = af.new_event_loop()
    seq = []

    async def main():
        event = af.Event()
        assert not event.is_set()

        async def waiter():
            await event.wait()
            seq.append("woken")

        async def setter():
            await af.sleep(0.01)
            event.set()
            seq.append("set")

        await af.gather(waiter(), setter())
        assert event.is_set()
        event.clear()
        assert not event.is_set()
    run(loop, main())
    assert seq == ["set", "woken"]


def test_semaphore_limits_concurrency():
    loop = af.new_event_loop()
    state = {"current": 0, "peak": 0}

    async def worker(sem):
        async with sem:
            state["current"] += 1
            state["peak"] = max(state["peak"], state["current"])
            await af.sleep(0.01)
            state["current"] -= 1

    async def main():
        sem = af.Semaphore(2)
        await af.gather(*[worker(sem) for _ in range(4)])
    run(loop, main())
    assert state["peak"] == 2
    assert state["current"] == 0


def test_queue_order_and_join():
    loop = af.new_event_loop()

    async def main():
        queue = af.Queue()
        for item in (1, 2, 3):
            await queue.put(item)
        assert queue.qsize() == 3
        got = [await queue.get(), await queue.get()]
        queue.task_done()
        queue.task_done()
        got.append(await queue.get())
        queue.task_done()
        await queue.join()
        assert queue.empty()
        return got
    assert run(loop, main()) == [1, 2, 3]


def test_queue_maxsize_blocks_putter():
    loop = af.new_event_loop()
    seq = []

    async def main():
        queue = af.Queue(maxsize=1)
        await queue.put("first")
        assert queue.full()

        async def putter():
            await queue.put("second")
            seq.append("put-done")

        task = loop.create_task(putter())
        await af.sleep(0.02)
        assert seq == []
        assert await queue.get() == "first"
        await task
        assert seq == ["put-done"]
        assert await queue.get() == "second"
    run(loop, main())


# ---------------------------------------------------------------- timeouts
def test_timeout_raises_on_long_sleep():
    loop = af.new_event_loop()

    async def main():
        try:
            async with af.timeout(0.01):
                await af.sleep(10)
            raise AssertionError("timeout should raise")
        except TimeoutError:
            return "timed-out"
    assert run(loop, main()) == "timed-out"


def test_timeout_at_raises_on_long_sleep():
    loop = af.new_event_loop()

    async def main():
        try:
            async with af.timeout_at(loop.time() + 0.01):
                await af.sleep(10)
            raise AssertionError("timeout_at should raise")
        except TimeoutError:
            return "timed-out"
    assert run(loop, main()) == "timed-out"


def test_timeout_allows_fast_work():
    loop = af.new_event_loop()

    async def main():
        async with af.timeout(5):
            await af.sleep(0.01)
            return "ok"
    assert run(loop, main()) == "ok"


# -------------------------------------------------------------- combinators
def test_gather_results_in_argument_order():
    loop = af.new_event_loop()

    async def job(value, delay):
        await af.sleep(delay)
        return value

    async def main():
        return await af.gather(job(1, 0.03), job(2, 0.01), job(3, 0.02))
    assert run(loop, main()) == [1, 2, 3]


def test_gather_return_exceptions():
    loop = af.new_event_loop()

    async def boom():
        await af.sleep(0.01)
        raise ValueError("bad")

    async def fine():
        await af.sleep(0.02)
        return 7

    async def main():
        return await af.gather(boom(), fine(), return_exceptions=True)
    results = run(loop, main())
    assert isinstance(results[0], ValueError)
    assert results[1] == 7


def test_gather_exception_propagates():
    loop = af.new_event_loop()

    async def boom():
        await af.sleep(0.01)
        raise RuntimeError("bad")

    async def main():
        try:
            await af.gather(boom())
            raise AssertionError("gather should raise")
        except RuntimeError:
            return "raised"
    assert run(loop, main()) == "raised"


def test_wait_all_completed():
    loop = af.new_event_loop()

    async def job(value, delay):
        await af.sleep(delay)
        return value

    async def main():
        tasks = [loop.create_task(job(1, 0.01)),
                 loop.create_task(job(2, 0.02))]
        done, pending = await af.wait(tasks)
        assert pending == set()
        assert sorted(t.result() for t in done) == [1, 2]
    run(loop, main())


def test_wait_timeout_splits_done_and_pending():
    loop = af.new_event_loop()

    async def job(value, delay):
        await af.sleep(delay)
        return value

    async def main():
        fast = loop.create_task(job("fast", 0.01))
        slow = loop.create_task(job("slow", 0.2))
        done, pending = await af.wait([fast, slow], timeout=0.05)
        assert done == {fast}
        assert pending == {slow}
        assert await slow == "slow"
    run(loop, main())


def test_shield_protects_inner_from_cancellation():
    loop = af.new_event_loop()
    seq = []

    async def inner():
        await af.sleep(0.05)
        seq.append("inner-done")
        return 42

    async def main():
        inner_task = loop.create_task(inner())
        shielded = af.shield(inner_task)

        async def waiter():
            return await shielded

        outer = loop.create_task(waiter())
        await af.sleep(0.01)
        outer.cancel()
        try:
            await outer
            raise AssertionError("outer should be cancelled")
        except af.CancelledError:
            pass
        assert outer.cancelled()
        assert await inner_task == 42
    run(loop, main())
    assert seq == ["inner-done"]
