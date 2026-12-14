import math
import pytest
from llm_lab.embeddings.base import Embedder, cosine

def test_embed_dimensions():
    embedder = Embedder(dim=128)
    text_chunks = ["This is text chunk 1", "This is text chunk 2"]

    vectors = embedder.embed(text_chunks)
    assert len(vectors) == 2
    assert len(vectors[0]) == 128
    assert len(vectors[1]) == 128
    assert all(isinstance(val, float) for vec in vectors for val in vec)

def test_embed_one_matches_embed():
    embedder = Embedder(dim=64)
    text = "Hellow I'm confused and lonely :)"

    single_vec = embedder.embed_one(text)
    vec_list = embedder.embed([text])
    assert len(single_vec) == 64
    assert len(vec_list) == 1
    assert single_vec == vec_list[0]

def test_vectors_normalized():
    embedder = Embedder(dim=384)
    vectors = embedder.embed_one("Hello world")
    
    norm = math.sqrt(sum(v * v for v in vectors))
    assert math.isclose(norm, 1.0, rel_tol=1e-6)
    
def test_cosine_similarity():
    embedder = Embedder(dim=384)
    text_a = "The cat sat on the mat"
    text_b = "The feline rested upon the rug"
    text_c = "Penguins live in Antarctica"
    
    cos_ab = cosine(embedder.embed_one(text_a), embedder.embed_one(text_b))
    cos_ac = cosine(embedder.embed_one(text_a), embedder.embed_one(text_c))
    
    assert cos_ab > cos_ac
    # assert 0.0 < cos_ab <= 1.0
    # assert 0.0 < cos_ac <= 1.0

def test_cosine_dim_mismatch():
    with pytest.raises(ValueError):
        cosine([1.0, 2.6], [1.1, 2.4, 3.8])
