class VectorStore:
    """Placeholder semantic retrieval backend."""

    async def upsert(self, ids: list[str], vectors: list[list[float]], metadata: list[dict]) -> None:
        _ = (ids, vectors, metadata)

    async def query(self, vector: list[float], top_k: int = 10) -> list[dict]:
        _ = (vector, top_k)
        return []
