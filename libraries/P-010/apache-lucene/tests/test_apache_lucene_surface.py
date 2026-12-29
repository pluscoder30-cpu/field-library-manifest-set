
import lucenefield as L
DOCS=["the quick brown fox","the lazy dog","quick quick hare"]
def test_tokenize(): assert L.tokenize("The Quick Fox")==["the","quick","fox"]
def test_doc_count(): assert L.document_count(DOCS)==3
def test_tf(): assert L.term_frequency(DOCS[2],"quick")==2
def test_df(): assert L.document_frequency(DOCS,"quick")==2
def test_postings(): assert L.postings(DOCS,"the")==[0,1]
def test_total_terms(): assert L.total_terms(DOCS)==10
def test_unique(): assert L.unique_terms_count(DOCS)==7
def test_tfidf_zero(): assert L.tfidf_score(DOCS,1,"quick")==0.0
def test_tfidf_positive(): assert L.tfidf_score(DOCS,2,"quick")>L.tfidf_score(DOCS,0,"quick")>0
def test_search(): assert L.search(DOCS,"quick")==[2,0]
def test_search_absent(): assert L.search(DOCS,"zebra")==[]
def test_contains(): assert L.contains_term(DOCS[0],"fox") is True and L.contains_term(DOCS[0],"dog") is False
def test_index_size(): assert L.index_size(DOCS)==9
def test_ordered():
    L.document_count(DOCS); assert L.last_call_ordered() is True
