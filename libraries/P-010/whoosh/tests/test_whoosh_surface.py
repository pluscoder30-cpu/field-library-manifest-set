
import whooshfield as W
DOCS=["the quick brown fox jumps","the lazy dog sleeps","the quick fox runs quick"]
def test_tokenize(): assert W.tokenize("The Quick")==["the","quick"]
def test_doc_count(): assert W.document_count(DOCS)==3
def test_tf(): assert W.term_frequency(DOCS[2],"quick")==2
def test_df(): assert W.document_frequency(DOCS,"quick")==2
def test_postings(): assert W.postings(DOCS,"fox")==[0,2]
def test_positions(): assert W.term_positions(DOCS[2],"quick")==[1,4]
def test_phrase(): assert W.phrase_search(DOCS,"quick fox")==[2]
def test_phrase_none(): assert W.phrase_search(DOCS,"fox quick")==[]
def test_and(): assert W.boolean_and(DOCS,"quick","fox")==[0,2]
def test_or(): assert W.boolean_or(DOCS,"dog","fox")==[0,1,2]
def test_search(): assert W.search(DOCS,"quick")==[2,0]
def test_top_terms(): assert W.top_terms(DOCS[2],2)==[["quick",2],["the",1]]
def test_total_terms(): assert W.total_terms(DOCS)==14
def test_ordered():
    W.document_count(DOCS); assert W.last_call_ordered() is True
