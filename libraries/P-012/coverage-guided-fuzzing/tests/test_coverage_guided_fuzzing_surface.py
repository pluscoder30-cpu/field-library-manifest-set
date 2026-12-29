

import coverageguidedfuzzingfield as S
def test_covered(): assert S.covered_count([1,0,1,1])==3
def test_branch(): assert S.branch_count([1,0,1,1])==4
def test_new(): assert S.new_coverage([1,0,1,0],[0,1,1,1])==2
def test_interesting(): assert S.is_interesting([1,0],[0,1]) is True and S.is_interesting([1,1],[1,0]) is False
def test_first_new(): assert S.first_new_index([1,0,1,0],[0,1,1,1])==1 and S.first_new_index([1,1],[1,1])==-1
def test_merged(): assert S.merged_coverage([1,0,0],[0,1,0])==[1,1,0]
def test_corpus_cov(): assert S.corpus_coverage([[1,0,0],[0,1,0],[0,0,1]])==[1,1,1]
def test_corpus_count(): assert S.corpus_covered_count([[1,0,0],[0,1,0]])==2 and S.corpus_covered_count([])==0
def test_best_gain(): assert S.best_gain([1,0,0],[[0,1,0],[0,1,1]])==2 and S.best_gain([1],[])==0
def test_best_idx(): assert S.best_candidate_index([1,0,0],[[0,1,0],[0,1,1]])==1 and S.best_candidate_index([1,1],[[1,0]])==-1
def test_executions(): assert S.total_executions([[1],[0],[1]])==3
def test_gain_total(): assert S.gain_total([1,0,0],[[0,1,0],[0,0,1]])==2
def test_ordered():
    S.covered_count([1]); assert S.last_call_ordered() is True
