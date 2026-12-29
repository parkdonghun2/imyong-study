from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_curriculum():
    data = client.get("/api/curriculum").json()
    assert len(data["subjects"]) == 16
    area_ids = {a["id"] for s in data["subjects"] for a in s["areas"]}
    assert all(g["area_id"] in area_ids for g in data["generators"])  # 모든 유형이 단원 지도에 붙어 있다
    assert sum(s["generator_count"] for s in data["subjects"]) == len(data["generators"])


def test_session_and_grade():
    problems = client.post("/api/sessions", json={"count": 5}).json()["problems"]
    assert len(problems) == 5
    assert len({p["generator"] for p in problems}) == 5  # 유형이 5개면 하나씩 나온다
    p = problems[0]
    assert "solution" not in p
    res = client.post("/api/grade", json={"generator": p["generator"], "seed": p["seed"], "answers": {}}).json()
    assert res["correct"] is False and res["solution"]
    answers = {f["id"]: f["correct_answer"] for f in res["fields"]}
    again = client.post("/api/grade", json={"generator": p["generator"], "seed": p["seed"], "answers": answers}).json()
    assert again["correct"] is True


def test_session_by_generator_and_area():
    ps = client.post("/api/sessions", json={"generator": "cpm", "count": 3}).json()["problems"]
    assert [p["generator"] for p in ps] == ["cpm"] * 3
    ps = client.post("/api/sessions", json={"area_id": "os.io", "count": 2}).json()["problems"]
    assert {p["generator"] for p in ps} == {"disk_scheduling"}
    assert client.post("/api/sessions", json={"area_id": "edu.essence"}).status_code == 404
    assert client.post("/api/sessions", json={"generator": "nope"}).status_code == 404
    assert client.post("/api/grade", json={"generator": "nope", "seed": 1, "answers": {}}).status_code == 404
