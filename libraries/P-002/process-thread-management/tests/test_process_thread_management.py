"""Documented-surface battery for process-thread-management.

Run by the Board 000 harness on both builds (upstream/ plain reference
form and converted/ field form) with PYTHONPATH pointing at the build
under test. The surface is the documented process/thread management
function: process table, states, threads, fork/exec/exit/wait,
accounting, transition bookkeeping.
"""
import pytest

from ptmfield import (ProcessManager, READY, RUNNING, BLOCKED, ZOMBIE,
                      EXITED)


def boot():
    m = ProcessManager()
    init = m.create_process("init", memory=64)
    return m, init


def test_first_pid_is_one_and_main_thread_exists():
    m, init = boot()
    assert init == 1
    info = m.process_info(init)
    assert info["state"] == READY and info["parent"] is None
    assert info["memory"] == 64 and info["cpu_time"] == 0
    assert m.list_threads(init) == [1]
    assert m.thread_info(init, 1)["name"] == "main"


def test_create_child_bookkeeping():
    m, init = boot()
    child = m.create_process("shell", parent=init, memory=16)
    assert child == 2
    assert m.children_of(init) == [2]
    assert m.process_info(child)["parent"] == init
    assert m.list_processes() == [1, 2]


def test_dispatch_single_running():
    m, init = boot()
    child = m.create_process("worker", parent=init)
    m.dispatch(init)
    assert m.process_info(init)["state"] == RUNNING
    m.dispatch(child)
    assert m.process_info(child)["state"] == RUNNING
    assert m.process_info(init)["state"] == READY


def test_block_and_wake_process():
    m, init = boot()
    m.dispatch(init)
    m.block_process(init)
    assert m.process_info(init)["state"] == BLOCKED
    assert m.list_processes(state=BLOCKED) == [init]
    m.wake_process(init)
    assert m.process_info(init)["state"] == READY


def test_invalid_transitions_raise():
    m, init = boot()
    with pytest.raises(RuntimeError):
        m.wake_process(init)
    with pytest.raises(ProcessLookupError):
        m.process_info(999)
    with pytest.raises(ProcessLookupError):
        m.dispatch(999)


def test_fork_copies_image_and_memory_fresh_cpu_main_thread_only():
    m, init = boot()
    m.create_thread(init, "helper")
    m.charge_cpu(init, 5)
    child = m.fork_process(init)
    info = m.process_info(child)
    assert info["image"] == "init" and info["memory"] == 64
    assert info["cpu_time"] == 0 and info["parent"] == init
    assert m.list_threads(child) == [1]


def test_exec_bookkeeping():
    m, init = boot()
    m.create_thread(init, "helper")
    m.charge_cpu(init, 7)
    m.allocate_memory(init, 10)
    m.exec_process(init, "server")
    info = m.process_info(init)
    assert info["image"] == "server" and info["name"] == "server"
    assert info["cpu_time"] == 0 and info["memory"] == 0
    assert info["exec_count"] == 1
    assert m.list_threads(init) == [1]


def test_exit_leaves_zombie_and_wait_reaps():
    m, init = boot()
    child = m.create_process("job", parent=init)
    m.exit_process(child, status=3)
    assert m.process_info(child)["state"] == ZOMBIE
    assert m.process_info(child)["exit_status"] == 3
    assert m.totals()["zombie_count"] == 1
    assert m.wait_process(init) == (child, 3)
    assert m.list_processes() == [init]
    with pytest.raises(ProcessLookupError):
        m.wait_process(init)


def test_wait_returns_none_while_children_live():
    m, init = boot()
    m.create_process("job", parent=init)
    assert m.wait_process(init) is None


def test_exit_without_parent_reaps_at_once_and_reparents():
    m, init = boot()
    child = m.create_process("daemon", parent=init)
    grandchild = m.create_process("leaf", parent=child)
    m.exit_process(init)
    assert m.list_processes() == [child, grandchild]
    assert m.process_info(child)["parent"] is None
    m.exit_process(child, status=1)
    # child has no living parent: reaped at once; grandchild reparented
    # to no parent (pid 1 no longer stands)
    assert m.list_processes() == [grandchild]
    assert m.process_info(grandchild)["parent"] is None


def test_orphan_reparents_to_init():
    m, init = boot()
    child = m.create_process("mid", parent=init)
    leaf = m.create_process("leaf", parent=child)
    m.exit_process(child, status=0)
    assert m.process_info(leaf)["parent"] == init
    assert m.children_of(init) == sorted([child, leaf])
    assert m.wait_process(init) == (child, 0)
    assert m.children_of(init) == [leaf]


def test_thread_lifecycle():
    m, init = boot()
    tid = m.create_thread(init, "worker")
    assert tid == 2
    m.dispatch_thread(init, tid)
    assert m.thread_info(init, tid)["state"] == RUNNING
    assert m.thread_info(init, 1)["state"] == READY
    m.block_thread(init, tid)
    assert m.thread_info(init, tid)["state"] == BLOCKED
    m.wake_thread(init, tid)
    m.exit_thread(init, tid)
    assert m.thread_info(init, tid)["state"] == EXITED
    with pytest.raises(RuntimeError):
        m.exit_thread(init, tid)


def test_thread_tables_are_per_process():
    m, init = boot()
    other = m.create_process("other", parent=init)
    assert m.create_thread(init, "a") == 2
    assert m.create_thread(other, "b") == 2
    assert m.list_threads(init) == [1, 2]
    assert m.list_threads(other) == [1, 2]
    assert m.thread_info(other, 2)["name"] == "b"


def test_cpu_and_memory_accounting():
    m, init = boot()
    assert m.charge_cpu(init, 4) == 4
    tid = m.create_thread(init, "w")
    assert m.charge_thread_cpu(init, tid, 3) == 3
    assert m.process_info(init)["cpu_time"] == 7
    assert m.thread_info(init, tid)["cpu_time"] == 3
    assert m.allocate_memory(init, 8) == 72
    assert m.release_memory(init, 2) == 70
    with pytest.raises(ValueError):
        m.release_memory(init, 1000)
    with pytest.raises(ValueError):
        m.charge_cpu(init, 0)


def test_zombie_accrues_nothing_and_cannot_fork():
    m, init = boot()
    child = m.create_process("job", parent=init)
    m.exit_process(child, status=0)
    with pytest.raises(RuntimeError):
        m.charge_cpu(child, 1)
    with pytest.raises(RuntimeError):
        m.fork_process(child)
    with pytest.raises(RuntimeError):
        m.create_thread(child, "x")
    with pytest.raises(RuntimeError):
        m.exit_process(child)


def test_exit_marks_all_threads_exited():
    m, init = boot()
    child = m.create_process("job", parent=init)
    tid = m.create_thread(child, "w")
    m.exit_process(child, status=2)
    assert m.thread_info(child, 1)["state"] == EXITED
    assert m.thread_info(child, tid)["state"] == EXITED


def test_transition_log_order_and_shape():
    m, init = boot()
    m.dispatch(init)
    m.block_process(init)
    m.wake_process(init)
    log = m.transitions()
    assert [row[1] for row in log] == ["process", "process", "process"]
    assert [row[4] for row in log] == [RUNNING, BLOCKED, READY]
    seqs = [row[0] for row in log]
    assert seqs == sorted(seqs) and len(set(seqs)) == len(seqs)


def test_totals():
    m, init = boot()
    a = m.create_process("a", parent=init, memory=10)
    m.create_process("b", parent=init, memory=20)
    m.charge_cpu(a, 5)
    m.exit_process(a, status=0)
    t = m.totals()
    assert t["process_count"] == 3 and t["zombie_count"] == 1
    assert t["total_memory"] == 64 + 10 + 20
    assert t["total_cpu"] == 5
    assert t["thread_count"] == 3
