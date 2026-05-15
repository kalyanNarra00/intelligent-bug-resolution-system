from ibrs.retrieval.embedder import CodeEmbedder


def test_embed_text():
    embedder = CodeEmbedder()
    vector = embedder.embed("def get_user(user_id): return User.find(user_id)")
    assert isinstance(vector, list)
    assert len(vector) > 0
    assert all(isinstance(v, float) for v in vector)


def test_embed_batch():
    embedder = CodeEmbedder()
    texts = ["def foo(): pass", "class Bar: pass", "import os"]
    vectors = embedder.embed_batch(texts)
    assert len(vectors) == 3
    assert all(len(v) == len(vectors[0]) for v in vectors)


def test_embed_deterministic():
    embedder = CodeEmbedder()
    v1 = embedder.embed("hello world")
    v2 = embedder.embed("hello world")
    assert v1 == v2
