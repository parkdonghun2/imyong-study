"""서술형 채점. AI 응답은 가짜로 바꿔 넣어 실제 API 를 부르지 않는다."""
import json
from types import SimpleNamespace

import httpx2
import openai
import pytest
from fastapi.testclient import TestClient

from app import ai_grader, curriculum, essays, records
from app.main import app

client = TestClient(app)
ID = "os-deadlock"
URL = f"/api/essays/{ID}/grade"


def _reply(levels, status="completed", tokens=(1000, 500)):
    body = {"criteria": [{"id": k, "comment": "까닭", "level": v} for k, v in levels.items()], "feedback": "조언"}
    return SimpleNamespace(status=status, output_text=json.dumps(body, ensure_ascii=False),
                           usage=SimpleNamespace(input_tokens=tokens[0], output_tokens=tokens[1]))


@pytest.fixture
def fake_ai(monkeypatch):
    """fake_ai.reply 에 넣은 응답을 돌려주거나(예외면 던지고) 받은 요청을 calls 에 모은다."""
    fake = SimpleNamespace(calls=[], reply=_reply({"c1": "full", "c2": "partial", "c3": "none"}))

    def create(**kwargs):
        fake.calls.append(kwargs)
        if isinstance(fake.reply, Exception):
            raise fake.reply
        return fake.reply

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(ai_grader, "_client", lambda: SimpleNamespace(responses=SimpleNamespace(create=create)))
    return fake


def test_essay_data_is_valid():
    assert len(essays.load()) == len(json.loads(essays.DATA.read_text(encoding="utf-8")))  # id 가 겹치지 않는다
    for e in essays.load().values():
        assert e["area_id"] in curriculum.area_ids()
        assert essays.total_points(e) == 4
        assert len({c["id"] for c in e["criteria"]}) == len(e["criteria"])
        assert e["model_answer"] and e["source"]


def test_answers_are_hidden_until_asked():
    data = client.get(f"/api/essays/{ID}").json()
    assert set(data["essay"]) == {"id", "title", "area_id", "question", "total"}
    assert data["ai"]["ready"] is False and "OPENAI_API_KEY" in data["ai"]["reason"]
    assert client.get(f"/api/essays/{ID}/key").json()["model_answer"]
    assert client.get("/api/essays/nope").status_code == 404


def test_score_is_computed_from_levels(fake_ai):
    r = client.post(URL, json={"answer": "상호 배제, 점유와 대기, 비선점, 환형 대기"}).json()
    assert (r["score"], r["total"]) == (2.5, 4)  # 2점 충족 + 1점 부분 충족
    assert [c["earned"] for c in r["criteria"]] == [2, 0.5, 0]
    assert client.get("/api/stats").json()["today_count"] == 1  # 서술형도 오늘 푼 문제로 센다
    assert records.ai_cost_today() == pytest.approx((1000 * 2.5 + 500 * 10) / 1e6)
    assert "환형 대기" in fake_ai.calls[0]["input"] and fake_ai.calls[0]["store"] is False


def test_no_call_without_key_or_answer(fake_ai, monkeypatch):
    assert client.post(URL, json={"answer": "  "}).status_code == 400
    assert client.post(URL, json={"answer": "가" * 2001}).status_code == 422
    monkeypatch.delenv("OPENAI_API_KEY")
    assert client.post(URL, json={"answer": "답"}).status_code == 503
    assert fake_ai.calls == []


def test_daily_limit_blocks_before_calling(fake_ai):
    records.add_ai_cost("gpt-6.2-sol", 4.95)  # 한 번 더 부르면 5달러를 넘을 수 있다
    res = client.post(URL, json={"answer": "답"})
    assert res.status_code == 503 and "한도" in res.json()["detail"]
    assert fake_ai.calls == []


def test_unknown_model_is_refused(fake_ai, monkeypatch):
    monkeypatch.setenv("OPENAI_MODEL", "mystery")
    assert client.post(URL, json={"answer": "답"}).status_code == 503
    assert fake_ai.calls == []


@pytest.mark.parametrize("reply", [
    _reply({"c1": "full", "c2": "full", "c3": "full"}, status="incomplete"),
    _reply({"c1": "full"}),
    SimpleNamespace(status="completed", output_text="", usage=SimpleNamespace(input_tokens=10, output_tokens=10)),
])
def test_bad_reply_is_not_scored_but_is_charged(fake_ai, reply):
    fake_ai.reply = reply
    assert client.post(URL, json={"answer": "답"}).status_code == 503
    assert records.ai_cost_today() > 0
    assert client.get("/api/stats").json()["today_count"] == 0


def test_api_errors_become_messages(fake_ai):
    request = httpx2.Request("POST", "https://example.test")
    fake_ai.reply = openai.AuthenticationError("bad", response=httpx2.Response(401, request=request), body=None)
    assert "키" in client.post(URL, json={"answer": "답"}).json()["detail"]
    assert records.ai_cost_today() == 0
    fake_ai.reply = openai.APITimeoutError(request=request)
    assert client.post(URL, json={"answer": "답"}).status_code == 503
    assert records.ai_cost_today() == pytest.approx(0.1)  # 요금이 나갔을 수 있어 최대치로 잡는다


def test_key_is_read_from_env_file(tmp_path, monkeypatch):
    env = tmp_path / "some.env"
    monkeypatch.setattr(ai_grader, "ENV_PATH", env)
    assert ai_grader.status()["ready"] is False
    env.write_text("OPENAI_API_KEY=abc\nOPENAI_MODEL=\nAI_DAILY_LIMIT_USD=\n", encoding="utf-8")
    assert ai_grader.status() == {"ready": True, "reason": "", "spent_today_usd": 0, "daily_limit_usd": 5.0}
