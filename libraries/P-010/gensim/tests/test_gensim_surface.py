
import gensimfield as G
DOCS=[["cat","sat","mat"],["cat","dog"],["dog","dog","bird"]]
VOCAB=G.build_vocab(DOCS)
CORPUS=[G.doc2bow(d, VOCAB) for d in DOCS]
def test_vocab(): assert VOCAB==["cat","sat","mat","dog","bird"]
def test_vocab_size(): assert G.vocab_size(DOCS)==5
def test_bow(): assert G.doc2bow(["dog","dog","bird"], VOCAB)==[[3,2],[4,1]]
def test_bow_sorted(): assert G.doc2bow(["bird","cat"], VOCAB)==[[0,1],[4,1]]
def test_bow_total(): assert G.bow_total(CORPUS[2])==3
def test_corpus_size(): assert G.corpus_size(CORPUS)==3
def test_total_tokens(): assert G.total_tokens(CORPUS)==8
def test_dfs(): assert G.document_frequencies(CORPUS, 5)==[2,1,1,2,1]
def test_tfidf_len(): assert len(G.tfidf_transform(CORPUS[0], 3, [2,1,1,2,1]))==3
def test_tfidf_positive():
    w=G.tfidf_transform(CORPUS[0], 3, [2,1,1,2,1]); assert all(x[1]>0 for x in w)
def test_cosine_self(): assert abs(G.cosine_similarity(CORPUS[0], CORPUS[0])-1.0)<1e-9
def test_cosine_disjoint(): assert G.cosine_similarity([[0,1]], [[4,2]])==0.0
def test_most_similar(): assert G.most_similar(CORPUS[0], CORPUS, 1)==[0]
def test_ordered():
    G.corpus_size(CORPUS); assert G.last_call_ordered() is True
