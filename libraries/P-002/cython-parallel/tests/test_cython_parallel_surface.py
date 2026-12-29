import pytest
from cythonparallel import partition, prange_run, Reduction, PrivateScope

def test_static_even_split():
    p = partition(10, num_threads=2, schedule="static")
    assert p.per_worker_counts() == [5, 5] and p.per_worker_chunks() == [[[0,1,2,3,4]], [[5,6,7,8,9]]]
def test_static_uneven_split_first_workers_get_remainder():
    p = partition(10, num_threads=3, schedule="static")
    assert p.per_worker_counts() == [4, 3, 3]
def test_static_chunksize_round_robin():
    p = partition(10, num_threads=2, schedule="static", chunksize=3)
    assert p.per_worker_chunks() == [[[0,1,2],[6,7,8]], [[3,4,5],[9]]]
def test_dynamic_default_chunk_one():
    p = partition(6, num_threads=2, schedule="dynamic")
    assert p.per_worker_counts() == [3, 3] and len(p.chunks) == 6
def test_dynamic_chunksize():
    p = partition(9, num_threads=3, schedule="dynamic", chunksize=2)
    assert p.per_worker_counts() == [4, 2, 3] or p.per_worker_counts() == [4, 3, 2]
    assert p.total() == 9
def test_guided_shrinking_chunks():
    p = partition(20, num_threads=2, schedule="guided")
    sizes = [len(c.indices) for c in p.chunks]
    assert sizes[0] == 10 and all(a >= b for a, b in zip(sizes, sizes[1:])) and sum(sizes) == 20
def test_guided_chunksize_floor():
    p = partition(10, num_threads=4, schedule="guided", chunksize=3)
    assert all(len(c.indices) >= 3 or c is p.chunks[-1] for c in p.chunks) and p.total() == 10
def test_runtime_resolves_dynamic():
    p = partition(6, num_threads=2, schedule="runtime", runtime_schedule="dynamic")
    assert p.resolved_schedule == "dynamic" and len(p.chunks) == 6
def test_runtime_default_static():
    p = partition(6, num_threads=2, schedule="runtime")
    assert p.resolved_schedule == "static" and p.per_worker_counts() == [3, 3]
def test_range_start_stop_step():
    p = partition(2, 12, 3, num_threads=2, schedule="static")
    assert p.total() == 4 and p.per_worker_chunks()[0] == [[2, 5]]
def test_stamps_strictly_increasing():
    p = partition(12, num_threads=3, schedule="dynamic", chunksize=2)
    s = p.stamps(); assert all(a < b for a, b in zip(s, s[1:]))
def test_bad_schedule_and_threads_rejected():
    with pytest.raises(ValueError): partition(5, schedule="bogus")
    with pytest.raises(ValueError): partition(5, num_threads=0)
    with pytest.raises(ValueError): partition(5, chunksize=0)
def test_run_values_in_iteration_order():
    r = prange_run(lambda i, local: i * i, 8, num_threads=3, schedule="dynamic", chunksize=2)
    assert r.values == [0, 1, 4, 9, 16, 25, 36, 49]
def test_reduction_sum():
    r = prange_run(lambda i, local: i, 10, num_threads=2, reduction_op="+")
    assert r.reduction == 45
def test_reduction_product_and_min_max():
    assert prange_run(lambda i, local: i + 1, 4, reduction_op="*").reduction == 24
    assert prange_run(lambda i, local: i * 3, 6, reduction_op="max").reduction == 15
    assert prange_run(lambda i, local: i + 2, 6, reduction_op="min").reduction == 2
def test_reduction_subtract_with_init():
    r = prange_run(lambda i, local: 1, 3, reduction_op="-", reduction_init=10)
    assert r.reduction == 7
def test_reduction_object_direct():
    red = Reduction("+", 5); red.add(3); red.add(2); assert red.value == 10
    with pytest.raises(ValueError): Reduction("bogus")
def test_private_copies_independent():
    s = PrivateScope({"x": 1}); a = s.for_chunk(0); b = s.for_chunk(1)
    a["x"] = 99; assert b["x"] == 1 and s.copies()[1]["x"] == 1
def test_lastprivate_from_last_iteration():
    def body(i, local): local["seen"] = i * 10; return i
    r = prange_run(body, 7, num_threads=3, schedule="dynamic", private={"seen": -1}, lastprivate_names=("seen",))
    assert r.lastprivate_values == {"seen": 60}
def test_empty_range():
    p = partition(0, num_threads=2); assert p.total() == 0 and p.chunks == []
    r = prange_run(lambda i, local: i, 0, reduction_op="+"); assert r.values == [] and r.reduction == 0
def test_partition_bookkeeping_dict():
    d = partition(9, num_threads=3, schedule="static", chunksize=3).as_dict()
    assert d["total"] == 9 and d["per_worker_counts"] == [3, 3, 3] and len(d["chunks"]) == 3
