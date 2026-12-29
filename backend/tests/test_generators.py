"""무작위로 만든 문제가 항상 풀 수 있고, 정답을 넣으면 맞다고 채점되는지 확인한다."""
import pytest

from app import generators, grading
from app.generators import cpm, disk_scheduling, huffman

SEEDS = range(300)


@pytest.mark.parametrize("key", list(generators.REGISTRY))
def test_generated_problems_are_gradable(key):
    for seed in SEEDS:
        p = generators.generate(key, seed)
        assert p.public() == generators.generate(key, seed).public()  # 같은 seed 는 같은 문제
        assert "answer" not in str(p.public())
        answers = {f.id: grading.display(f) for f in p.fields}
        result = grading.grade(p, answers)
        assert result["correct"], (key, seed, result)
        assert not grading.grade(p, {})["correct"]
        assert p.solution


def test_disk_requests_are_valid():
    for seed in SEEDS:
        params = disk_scheduling.random_params(__import__("random").Random(seed))
        q, head = params["queue"], params["head"]
        assert len(set(q)) == len(q) and head not in q
        assert all(0 < r < params["max_cyl"] for r in q)


def test_huffman_is_prefix_free_and_optimal_shape():
    import random
    for seed in SEEDS:
        params = huffman.random_params(random.Random(seed))
        _, codes, steps = huffman.build_tree(params["freqs"])
        values = list(codes.values())
        assert not any(a != b and b.startswith(a) for a in values for b in values)
        assert len(steps) == len(values) - 1


def test_cpm_has_single_critical_path():
    import random
    for seed in SEEDS:
        params = cpm.random_params(random.Random(seed))
        r = cpm.analyze(params["acts"])
        assert len(r["critical_paths"]) == 1
        path = r["critical_paths"][0]
        assert sum(params["acts"][n][0] for n in path) == r["duration"]
        assert all(v >= 0 for v in r["slack"].values())


def test_answer_formats():
    from app.generators.base import AnswerField as F
    assert grading.is_correct(F("a", "", "int", 16384), "16,384회")
    assert grading.is_correct(F("a", "", "int", 2), " 2일 ")
    assert not grading.is_correct(F("a", "", "int", 2), "12")
    assert grading.is_correct(F("a", "", "expr", list("+-/ABC")), "+ - / a b c")
    assert grading.is_correct(F("a", "", "expr", list("AB*")), "A B ×")
    assert not grading.is_correct(F("a", "", "expr", list("AB*")), "B A *")
    assert grading.is_correct(F("a", "", "path", list("ACEG")), "A-C-E-G")
    assert grading.is_correct(F("a", "", "path", list("ACEG")), "a → c → e → g")
    assert grading.is_correct(F("a", "", "bits", "0101"), "01 01")
    assert not grading.is_correct(F("a", "", "bits", "0101"), "101")
    assert grading.is_correct(F("a", "", "hex", 0x9F), "9f")
    assert grading.is_correct(F("a", "", "hex", 0x9F), "0x9F")
    assert grading.is_correct(F("a", "", "hex", 0x0A), "0AH")
    assert grading.is_correct(F("a", "", "decimal", 0.8), "4/5")
    assert grading.is_correct(F("a", "", "decimal", 0.8), "80%")
    assert grading.is_correct(F("a", "", "int_list", [3, 1, 2]), "3, 1, 2")
