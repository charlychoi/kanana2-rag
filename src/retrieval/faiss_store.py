"""Persistent local semantic retrieval using SentenceTransformers and FAISS."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Protocol


class Embedder(Protocol):
    def encode(self, values: list[str], **kwargs): ...


@lru_cache(maxsize=2)
def _load_embedder(model_name: str):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name, device="cpu")


class FaissStore:
    """Cosine-similarity index with persisted metadata kept outside Git."""

    def __init__(self, directory: Path, model_name: str, embedder: Embedder | None = None):
        self.directory = directory
        self.index_path = directory / "index.faiss"
        self.metadata_path = directory / "chunks.json"
        self.model_name = model_name
        self._embedder = embedder
        directory.mkdir(parents=True, exist_ok=True)

    @property
    def embedder(self) -> Embedder:
        return self._embedder or _load_embedder(self.model_name)

    def rebuild(self, chunks: list[dict]) -> None:
        import faiss

        if not chunks:
            self.index_path.unlink(missing_ok=True)
            self._write_metadata([])
            return
        index = None
        for start in range(0, len(chunks), 32):
            vectors = self._encode([item["text"] for item in chunks[start : start + 32]], query=False)
            if index is None:
                index = faiss.IndexFlatIP(vectors.shape[1])
            index.add(vectors)
        if index is None:
            return
        faiss.write_index(index, str(self.index_path))
        self._write_metadata(chunks)

    def search(self, query: str, limit: int = 8, min_score: float = 0.45) -> list[dict]:
        import faiss

        if not self.index_path.exists():
            return []
        metadata = self._read_metadata()
        if not metadata:
            return []
        index = faiss.read_index(str(self.index_path))
        scores, ids = index.search(self._encode([query], query=True), min(limit, len(metadata)))
        hits = []
        for score, row_id in zip(scores[0], ids[0]):
            if row_id < 0 or float(score) < min_score:
                continue
            hit = dict(metadata[row_id])
            hit["score"] = round(float(score), 3)
            hit["reason"] = "로컬 벡터 유사도"
            hits.append(hit)
        return hits

    def _encode(self, values: list[str], *, query: bool):
        import numpy as np

        prefix = "query: " if query else "passage: "
        vectors = self.embedder.encode(
            [prefix + value for value in values],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return np.asarray(vectors, dtype="float32")

    def _read_metadata(self) -> list[dict]:
        if not self.metadata_path.exists():
            return []
        return json.loads(self.metadata_path.read_text(encoding="utf-8"))

    def _write_metadata(self, chunks: list[dict]) -> None:
        self.metadata_path.write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf-8")
