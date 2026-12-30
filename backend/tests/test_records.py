from datetime import date, datetime

from fastapi.testclient import TestClient

from app import records
from app.main import app

client = TestClient(app)

WRONG = {"correct": False, "correct_count": 0, "total_count": 2}


def _grade(generator, seed, answers):
    return client.post("/api/grade", json={"generator": generator, "seed": seed, "answers": answers}).json()


def _review(count=5):
    return client.post("/api/sessions", json={"review": True, "count": count})


def test_wrong_problem_comes_back_until_solved():
    assert client.get("/api/stats").json() == {"streak_days": 0, "today_count": 0, "review_count": 0}
    assert _review().status_code == 404

    result = _grade("cpm", 7, {})
    assert client.get("/api/stats").json() == {"streak_days": 1, "today_count": 1, "review_count": 1}

    problems = _review().json()["problems"]
    assert problems == [client.get("/api/problems/cpm/7").json()]  # 같은 수치 그대로, 한 번만

    _grade("cpm", 7, {f["id"]: f["correct_answer"] for f in result["fields"]})
    assert client.get("/api/stats").json()["review_count"] == 0
    assert _review().status_code == 404

    _grade("cpm", 7, {})  # 맞혔다가 다시 틀리면 다시 복습에 들어간다
    assert client.get("/api/stats").json()["review_count"] == 1


def test_review_takes_oldest_first_up_to_count():
    for seed in range(4):
        _grade("huffman", seed, {})
    assert [p["seed"] for p in _review(count=3).json()["problems"]] == [0, 1, 2]


def test_unknown_generator_is_not_reviewed():
    records.add("removed_type", 1, WRONG)
    assert records.to_review() == []


def test_streak():
    for day in (25, 27, 28, 29):
        records.add("cpm", day, WRONG, datetime(2026, 12, day, 23, 59))
    assert records.stats(date(2026, 12, 29))["streak_days"] == 3
    assert records.stats(date(2026, 12, 30))["streak_days"] == 3  # 오늘 아직 안 풀었어도 유지
    assert records.stats(date(2026, 12, 31))["streak_days"] == 0  # 하루를 건너뛰면 끊긴다
    assert records.stats(date(2026, 12, 30))["today_count"] == 0

    records.add("cpm", 31, WRONG, datetime(2026, 12, 30, 0, 0))
    assert records.stats(date(2026, 12, 30))["streak_days"] == 4
