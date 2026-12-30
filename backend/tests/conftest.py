import pytest

from app import records


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """테스트가 실제 학습 기록을 건드리지 않도록 매번 빈 임시 DB 를 쓴다."""
    monkeypatch.setattr(records, "DB_PATH", tmp_path / "test.sqlite3")
