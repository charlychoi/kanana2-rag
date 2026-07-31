from src.ingestion import SourceManager


class FakeVectorStore:
    def __init__(self):
        self.chunks = []

    def rebuild(self, chunks):
        self.chunks = chunks

    def search(self, query, limit=8):
        if not self.chunks:
            return []
        return [
            {
                **self.chunks[0],
                "score": 0.91,
                "reason": "로컬 벡터 유사도",
            }
        ][:limit]


def test_upload_deduplicates_and_is_searchable(tmp_path):
    manager = SourceManager(tmp_path, FakeVectorStore())
    first = manager.import_upload("출장규정.md", "출장비 영수증은 7일 안에 제출합니다.".encode())
    second = manager.import_upload("copy.md", "출장비 영수증은 7일 안에 제출합니다.".encode())

    assert first.source_id == second.source_id
    assert len(manager.list_sources()) == 1
    assert manager.search("출장비 영수증")[0]["source_id"] == first.source_id


def test_delete_removes_source_and_chunks(tmp_path):
    manager = SourceManager(tmp_path, FakeVectorStore())
    source = manager.import_upload("교육.md", "교육 신청은 인사팀에 문의합니다.".encode())
    manager.delete_source(source.source_id)
    assert manager.list_sources() == []
    assert manager.search("교육") == []
