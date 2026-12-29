
import lz78field as L
def test_roundtrip_plain(): assert L.decompress(L.compress("hello"))=="hello"
def test_roundtrip_repeat(): assert L.decompress(L.compress("abcabcabc"))=="abcabcabc"
def test_roundtrip_empty(): assert L.decompress(L.compress(""))==""
def test_roundtrip_single(): assert L.decompress(L.compress("a"))=="a"
def test_first_token(): assert L.compress("a")==[[0,97]]
def test_token_count(): assert L.token_count(L.compress("ab"))==2
def test_dict_size_ab(): assert L.dictionary_size("ab")==3
def test_dict_grows_repeat(): assert L.dictionary_size("aaaa")>2
def test_roundtrip_long():
    s="mississippi mississippi"; assert L.decompress(L.compress(s))==s
def test_compresses():
    s="ababababab"; assert L.token_count(L.compress(s))<len(s)
def test_deterministic(): assert L.compress("banana")==L.compress("banana")
def test_ordered():
    L.compress("abc"); assert L.last_call_ordered() is True
