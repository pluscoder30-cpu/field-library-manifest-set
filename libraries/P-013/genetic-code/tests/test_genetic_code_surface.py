

import geneticcodefield as S
def test_count(): assert S.codon_count([11,22,33])==3
def test_total_code(): assert S.total_codon_code([11,22,33])==66
def test_max_code(): assert S.max_codon_code([11,55,33])==55 and S.max_codon_code([])==0
def test_min_code(): assert S.min_codon_code([11,55,33])==11 and S.min_codon_code([])==0
def test_total_residues(): assert S.total_residues([20,30,10])==60
def test_max_residues(): assert S.max_residues([20,45,10])==45 and S.max_residues([])==0
def test_min_residues(): assert S.min_residues([20,45,10])==10 and S.min_residues([])==0
def test_stop_count(): assert S.count_stop_codons([11,64,22,64],64)==2 and S.count_stop_codons([11,22],64)==0
def test_is_stop(): assert S.is_stop_codon(64,64) is True and S.is_stop_codon(11,64) is False
def test_first_stop(): assert S.first_stop_codon([11,64,22],64)==1 and S.first_stop_codon([11,22],64)==-1
def test_over_code(): assert S.count_over_code([11,55,33],40)==1
def test_residue_index(): assert S.residue_index(300,3)==100 and S.residue_index(300,0)==0 and S.total_residue_index([300,270],[3,3])==190
def test_translatable_and_ordered():
    assert S.is_translatable(30,10) is True and S.is_translatable(5,10) is False
    S.codon_count([1]); assert S.last_call_ordered() is True
