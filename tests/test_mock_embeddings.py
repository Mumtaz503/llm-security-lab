import pytest
import math
from llm_lab.embeddings.mock import MockEmbeddings

def test_text_initialization():
    embedder = MockEmbeddings()
    assert embedder.dim == 8
    assert embedder.name == "mock-embedder"

def test_value_err():
    with pytest.raises(ValueError) as e:
        MockEmbeddings(dim=0)
    assert "Invalid Dim" in str(e.value)

def test_small_dim():
    embedder = MockEmbeddings(dim=8)
    vec = embedder.vec(text="hello")
    assert len(vec) == 8
    assert all(-1.0 <= x <= 1.0 for x in vec)
    assert all(isinstance(x, float) for x in vec)

def test_block_boundary():
    embedder = MockEmbeddings(dim=32)
    vec = embedder.vec(text="hello")
    assert len(vec) == 32

def test_multi_block_dim():
    embedder = MockEmbeddings(dim=100)
    vec = embedder.vec(text="hello")
    assert len(vec) == 100

def test_unit_length():
    embedder = MockEmbeddings(dim=16)
    vec = embedder.vec(text="Any text")

    norm = math.sqrt(sum(x * x for x in vec))
    assert math.isclose(norm, 1.0, abs_tol=1e-6)

def test_no_repetition_across_blocks():
    embedder = MockEmbeddings(dim=64)

    vec = embedder.vec(text="A")
    block_size = 32

    first_half = vec[:block_size]
    second_half = vec[block_size:]

    assert first_half != second_half

def test_same_input_same_embedding():
    embedder = MockEmbeddings(dim=32)

    vec1 = embedder.vec(text="A")
    vec2 = embedder.vec(text="A")

    assert vec1 == vec2

def test_stability_over_multiple_calls():
    embedder = MockEmbeddings(dim=32)

    vec1 = embedder.vec(text="hello")
    vec2 = embedder.vec(text="hello")
    vec3 = embedder.vec(text="hello")

    assert vec1 == vec2 == vec3

def test_different_inputs_different_embeddings():
    embedder = MockEmbeddings(dim=32)

    vec1 = embedder.vec(text="A")
    vec2 = embedder.vec(text="B")
    vec3 = embedder.vec(text="C")

    assert vec1 != vec2
    assert vec1 != vec3
    assert vec2 != vec3

def test_embed_list():
    embedder = MockEmbeddings(dim=32)
    texts = ["A", "B", "C"]
    embeddings = embedder.embed(texts)
    assert len(embeddings) == 3
    assert all(len(vec) == 32 for vec in embeddings)
    assert all(isinstance(vec, list) for vec in embeddings)
    assert all(isinstance(x, float) for vec in embeddings for x in vec)
    assert embeddings[0] != embeddings[1]
    assert embeddings[1] != embeddings[2]
    assert embeddings[0] != embeddings[2]

def test_empty_input():
    embedder = MockEmbeddings()
    empty_input = []

    embeddings = embedder.embed(empty_input)
    assert embeddings == []

def test_empty_vec_input():
    embedder = MockEmbeddings(dim=64)
    vec = embedder.vec(text="")
    vec2 = embedder.vec(text="🚀 café")
    assert len(vec) == embedder.dim
    assert len(vec2) == embedder.dim
