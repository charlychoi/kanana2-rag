from src.ingestion import SourceManager


def test_upload_deduplicates_and_is_searchable(tmp_path):
    manager = SourceManager(tmp_path)
    first = manager.import_upload("출장규정.md", "출장비 영수증은 7일 안에 제출합니다.".encode())
    second = manager.import_upload("copy.md", "출장비 영수증은 7일 안에 제출합니다.".encode())

    assert first.source_id == second.source_id
    assert len(manager.list_sources()) == 1
    assert manager.search("출장비 영수증")[0]["source_id"] == first.source_id


def test_delete_removes_source_and_chunks(tmp_path):
    manager = SourceManager(tmp_path)
    source = manager.import_upload("교육.md", "교육 신청은 인사팀에 문의합니다.".encode())
    manager.delete_source(source.source_id)
    assert manager.list_sources() == []
    assert manager.search("교육") == []
