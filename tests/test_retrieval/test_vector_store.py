from ibrs.retrieval.vector_store import VectorStore
from ibrs.retrieval.embedder import CodeEmbedder


def test_add_and_query(tmp_path):
    store = VectorStore(persist_dir=str(tmp_path / "chroma"))
    embedder = CodeEmbedder()

    store.add(
        ids=["f1", "f2", "f3"],
        documents=[
            "def get_user(user_id): return User.find(user_id)",
            "class User: pass",
            "def validate(obj): return obj is not None",
        ],
        embeddings=embedder.embed_batch([
            "def get_user(user_id): return User.find(user_id)",
            "class User: pass",
            "def validate(obj): return obj is not None",
        ]),
        metadatas=[
            {"file": "app.py", "type": "function"},
            {"file": "models.py", "type": "class"},
            {"file": "utils.py", "type": "function"},
        ],
    )

    results = store.query(
        query_embedding=embedder.embed("find user by id"),
        n_results=2,
    )
    assert len(results) <= 2
    assert all("id" in r and "document" in r for r in results)


def test_query_empty_store(tmp_path):
    store = VectorStore(persist_dir=str(tmp_path / "chroma"))
    embedder = CodeEmbedder()
    results = store.query(
        query_embedding=embedder.embed("anything"),
        n_results=5,
    )
    assert results == []
