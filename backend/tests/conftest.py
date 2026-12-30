import pytest

from app import ai_grader, records


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """테스트가 실제 학습 기록을 건드리지 않도록 매번 빈 임시 DB 를 쓴다."""
    monkeypatch.setattr(records, "DB_PATH", tmp_path / "test.sqlite3")


@pytest.fixture(autouse=True)
def no_real_ai(tmp_path, monkeypatch):
    """테스트가 실제 API 키를 읽거나 돈을 쓰지 않게 한다."""
    monkeypatch.setattr(ai_grader, "ENV_PATH", tmp_path / "none.env")
    for name in ("OPENAI_API_KEY", "OPENAI_MODEL", "AI_DAILY_LIMIT_USD"):
        monkeypatch.delenv(name, raising=False)
