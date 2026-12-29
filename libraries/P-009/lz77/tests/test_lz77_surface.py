
import lz77field as L
def test_roundtrip_plain(): assert L.decompress(L.compress("hello world"))=="hello world"
def test_roundtrip_repeat(): assert L.decompress(L.compress("abcabcabcabc"))=="abcabcabcabc"
def test_roundtrip_aaaa(): assert L.decompress(L.compress("aaaaaaaaaa"))=="aaaaaaaaaa"
def test_roundtrip_empty(): assert L.decompress(L.compress(""))==""
def test_roundtrip_single(): assert L.decompress(L.compress("x"))=="x"
def test_compresses_repeat():
    t=L.compress("abcabcabcabc"); assert L.token_count(t) < L.original_length("abcabcabcabc")
def test_literal_token(): assert L.compress("z")==[[0,0,122]]
def test_token_count(): assert L.token_count(L.compress("hello"))==5
def test_original_length(): assert L.original_length("hello world")==11
def test_roundtrip_long():
    s="the quick brown fox jumps over the lazy dog, the quick brown fox"
    assert L.decompress(L.compress(s))==s
def test_deterministic(): assert L.compress("banana banana")==L.compress("banana banana")
def test_ordered():
    L.compress("abc"); assert L.last_call_ordered() is True
