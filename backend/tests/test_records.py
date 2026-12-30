from datetime import date, datetime

from fastapi.testclient import TestClient

from app import records
from app.main import app

client = TestClient(app)

WRONG = {"correct": False, "correct_count": 0, "total_count": 2}


def _grade(generator, seed, answers):
    return client.post("/api/grade", json={"generator": generator, "seed": seed, "answers": answers}).json()


def _review():
    return client.get("/api/review").json()["items"]


def test_wrong_problem_stays_until_solved():
    assert client.get("/api/stats").json() == {"streak_days": 0, "today_count": 0, "review_count": 0}
    assert _review() == []

    result = _grade("cpm", 7, {})
    answers = {f["id"]: f["correct_answer"] for f in result["fields"]}
    assert client.get("/api/stats").json() == {"streak_days": 1, "today_count": 1, "review_count": 1}
    [item] = _review()
    assert (item["solved"], item["wrong_count"]) == (False, 1)
    assert item["problem"] == client.get("/api/problems/cpm/7").json()  # 같은 수치 그대로, 정답은 없다

    _grade("cpm", 7, answers)
    assert client.get("/api/stats").json()["review_count"] == 0
    assert _review()[0]["solved"] is True  # 맞힌 뒤에도 다시 볼 수 있다

    _grade("cpm", 7, {})  # 맞혔다가 다시 틀리면 다시 복습에 들어간다
    assert client.get("/api/stats").json()["review_count"] == 1
    assert (len(_review()), _review()[0]["wrong_count"]) == (1, 2)

    _grade("cpm", 8, {f["id"]: f["correct_answer"] for f in _grade("cpm", 8, {})["fields"]})
    _grade("huffman", 1, {})
    assert [(i["generator"], i["seed"]) for i in _review()] == [("huffman", 1), ("cpm", 8), ("cpm", 7)]  # 최근 것부터


def test_never_wrong_is_not_listed():
    records.add("cpm", 3, {"correct": True, "correct_count": 2, "total_count": 2})
    assert _review() == []


def test_session_with_chosen_problems():
    def start(problems):
        return client.post("/api/sessions", json={"problems": problems})
    chosen = [{"generator": "huffman", "seed": 3}, {"generator": "cpm", "seed": 7}]
    assert [{"generator": p["generator"], "seed": p["seed"]} for p in start(chosen).json()["problems"]] == chosen
    assert start([{"generator": "nope", "seed": 1}]).status_code == 404
    assert start([]).status_code == 422
    assert start([{"generator": "cpm", "seed": i} for i in range(11)]).status_code == 422


def test_unknown_generator_is_not_reviewed():
    records.add("removed_type", 1, WRONG)
    assert records.wrong_problems() == []


def test_streak():
    for day in (25, 27, 28, 29):
        records.add("cpm", day, WRONG, datetime(2026, 12, day, 23, 59))
    assert records.stats(date(2026, 12, 29))["streak_days"] == 3
    assert records.stats(date(2026, 12, 30))["streak_days"] == 3  # 오늘 아직 안 풀었어도 유지
    assert records.stats(date(2026, 12, 31))["streak_days"] == 0  # 하루를 건너뛰면 끊긴다
    assert records.stats(date(2026, 12, 30))["today_count"] == 0

    records.add("cpm", 31, WRONG, datetime(2026, 12, 30, 0, 0))
    assert records.stats(date(2026, 12, 30))["streak_days"] == 4
