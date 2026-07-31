import numpy as np

from src.retrieval import FaissStore


class FakeEmbedder:
    def encode(self, values, **kwargs):
        return np.asarray(
            [[1.0, 0.0] if "출장" in value else [0.0, 1.0] for value in values], dtype="float32"
        )


def test_faiss_returns_semantically_matched_chunk_and_filters_weak_hits(tmp_path):
    store = FaissStore(tmp_path, "test-model", FakeEmbedder())
    store.rebuild(
        [
            {"chunk_id": "trip", "text": "출장비 영수증 제출 규정", "title": "출장 규정"},
            {"chunk_id": "security", "text": "비밀번호 보안 정책", "title": "보안 규정"},
        ]
    )

    hits = store.search("출장비 영수증은 언제 내나요?", min_score=0.8)

    assert [item["chunk_id"] for item in hits] == ["trip"]
    assert store.search("교육 신청", min_score=1.01) == []
