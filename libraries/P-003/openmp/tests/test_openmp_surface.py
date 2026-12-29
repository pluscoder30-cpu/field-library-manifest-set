import openmpfield as omp
def test_thread_counts_default_and_set():
    omp.omp_set_num_threads(4); assert omp.omp_get_max_threads()==4
    assert omp.omp_get_num_threads()==1 and omp.omp_get_thread_num()==0 and not omp.omp_in_parallel()
def test_parallel_region_tids():
    omp.omp_set_num_threads(4); seen=omp.parallel(lambda tid: (tid, omp.omp_get_thread_num(), omp.omp_get_num_threads(), omp.omp_in_parallel()))
    assert seen==[(i,i,4,True) for i in range(4)]
def test_parallel_explicit_threads():
    assert omp.parallel(lambda tid: tid*10, num_threads=3)==[0,10,20]
def test_parallel_for_squares():
    assert omp.parallel_for(8, lambda i: float(i*i))==[float(i*i) for i in range(8)]
def test_schedule_static_chunks():
    assert omp.schedule_chunks(10,4,"static")==[(0,3),(3,6),(6,9),(9,10)]
    assert omp.schedule_chunks(8,2,"static",chunk=2)==[(0,2),(2,4),(4,6),(6,8)]
def test_schedule_dynamic_guided():
    assert omp.schedule_chunks(5,2,"dynamic",chunk=2)==[(0,2),(2,4),(4,5)]
    assert omp.schedule_chunks(5,2,"guided",chunk=2)==[(0,2),(2,4),(4,5)]
def test_reduction_sum_prod_min_max():
    assert omp.parallel_for(10, lambda i: float(i), reduction=("sum",0.0))==45.0
    assert omp.parallel_for(4, lambda i: float(i+1), reduction=("prod",1.0))==24.0
    assert omp.parallel_for(5, lambda i: float(i+3), reduction=("min",float("inf")))==3.0
    assert omp.parallel_for(5, lambda i: float(i+3), reduction=("max",float("-inf")))==7.0
def test_sections():
    assert omp.sections([lambda: "a", lambda: "b", lambda: "c"])==["a","b","c"]
def test_single_master_barrier():
    assert omp.single(lambda: 42)==42 and omp.master(lambda tid: tid)==0 and omp.barrier() is True
def test_collapsed_range():
    assert omp.collapsed_range((2,3))==[(0,0),(0,1),(0,2),(1,0),(1,1),(1,2)]
def test_parallel_for_dynamic_result():
    assert omp.parallel_for(6, lambda i: float(i), schedule="dynamic", chunk=2)==[0.0,1.0,2.0,3.0,4.0,5.0]
