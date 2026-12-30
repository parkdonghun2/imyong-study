import pytest
from fastapi.testclient import TestClient

from app import concepts, generators, grading
from app.c_tracer import Unsupported, trace
from app.generators import c_loops, c_loops_drill
from app.generators.base import AnswerField
from app.main import app

client = TestClient(app)


def run(body):
    return trace(c_loops.program(body))


@pytest.mark.parametrize("body, out", [
    ('int i; for (i = 0; i < 3; i++) printf("%d ", i); printf("%d", i);', "0 1 2 3"),
    ('printf("%d %d %d", -7 / 2, -7 % 2, 7 / -2);', "-3 -1 -3"),  # C 는 0 쪽으로 버린다
    ('int a = 5; int b = a++; int c = ++a; printf("%d %d %d", a, b, c);', "7 5 7"),
    ('int a = 1; { int a = 9; printf("%d ", a); } printf("%d", a);', "9 1"),
    ('int a = 0; if (a != 0 && 1 / a) printf("x"); else printf("%d", !a);', "1"),
    ('int n = 0; do { n++; } while (n < 0); printf("%d", n);', "1"),
    ('int x = 9; switch (x) { case 1: printf("1"); } printf("end");', "end"),
    ('int i, j; for (i = 0; i < 2; i++) for (j = 0; j < 5; j++) { if (j == 1) break; printf("%d%d ", i, j); }', "00 10"),
])
def test_output(body, out):
    assert run(body)["output"].strip() == out


@pytest.mark.parametrize("body", [
    'int a; printf("%d", a);', "int a = 1 / 0;", "int a = 2147483647; a++;", "int n = 0; while (1) n = 1;",
    "float a = 1;", 'printf("%f", 1);', "int a[3];", "int n = 0; while (n < 1000) n++;", "int a = 010;",
])
def test_unclear_code_is_refused(body):
    with pytest.raises(Unsupported):
        run(body)


def test_steps_show_line_and_values():
    steps = run("int s = 0;\ns += 4;")["steps"]
    assert steps[-1]["line"] == 5  # 코드에서 s += 4; 가 있는 줄
    assert steps[-1]["vars"] == [{"name": "s", "value": "4"}]


def test_output_answers():
    f = AnswerField("o", "", "output", "1\n12\n")
    assert grading.is_correct(f, "1\n12")
    assert grading.is_correct(f, "1 \r\n12 \r\n")
    assert not grading.is_correct(f, "1 12")
    assert not grading.is_correct(AnswerField("o", "", "output", "1 2 "), "12")


def test_problems_print_something_and_stay_short():
    for key in ("c_loops_drill", "c_loops_easy", "c_loops_hard"):
        for seed in range(300):
            p = generators.generate(key, seed)
            steps = next(b for b in p.solution if b["type"] == "trace")["steps"]
            assert p.fields[0].answer.strip() and len(steps) <= 80, (key, seed, len(steps))
            assert p.concept_id in concepts.load()


def test_concept_api():
    c = client.get("/api/concepts/c-loops").json()
    assert [p["id"] for p in c["parts"]] == list(c_loops_drill.TOPICS)
    assert all(len(p["steps"]) > 2 for p in c["parts"])
    assert {p["generator"] for p in c["practice"]} | {c["drill"]} <= set(generators.REGISTRY)
    assert client.get("/api/concepts").json()["concepts"][0]["id"] == "c-loops"
    assert client.get("/api/concepts/nope").status_code == 404


@pytest.mark.parametrize("topic", c_loops_drill.TOPICS)
def test_topic_session_has_only_that_topic(topic):
    body = {"generator": "c_loops_drill", "topic": topic}
    problems = client.post("/api/sessions", json=body).json()["problems"]
    assert [p["concept_part"] for p in problems] == [topic] * 3
    assert [p["seed"] // 7 % 3 for p in problems] == [0, 1, 2]  # 쉬운 것부터


def test_unknown_topic():
    for body in ({"generator": "c_loops_drill", "topic": "x"}, {"generator": "cpm", "topic": "if"}, {"topic": "if"}):
        assert client.post("/api/sessions", json=body).status_code == 404
