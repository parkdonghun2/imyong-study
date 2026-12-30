"""정해진 답을 코드로 채점한다. 답의 종류(kind)마다 입력을 같은 모양으로 다듬어 비교한다."""
from __future__ import annotations

import re
from fractions import Fraction

from .generators.base import AnswerField, Problem

# 곱셈 기호로 쓴 글자 x 는 변수 x 와 헷갈리므로 바꾸지 않는다.
_OPERATORS = str.maketrans({"×": "*", "✕": "*", "÷": "/", "−": "-", "–": "-", "＋": "+", "－": "-"})


def _int(raw: str) -> int | None:
    s = raw.replace(",", "").strip()
    m = re.fullmatch(r"(-?\d+)\s*[^\d\s.]*", s)  # "301", "2일", "16,384회"
    return int(m.group(1)) if m else None


def _decimal(raw: str) -> Fraction | None:
    s = raw.replace(",", "").replace(" ", "")
    try:
        if s.endswith("%"):
            return Fraction(s[:-1]) / 100
        return Fraction(s)  # "0.8", "4/5"
    except (ValueError, ZeroDivisionError):
        return None


def _screen(raw: str) -> str:
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw.replace("\r\n", "\n").split("\n")]
    return "\n".join(lines).strip()


def normalize(kind: str, raw: str):
    """입력 글자를 비교할 수 있는 값으로 바꾼다. 알아볼 수 없으면 None."""
    raw = (raw or "").strip()
    if not raw:
        return None
    if kind == "int":
        return _int(raw)
    if kind == "decimal":
        return _decimal(raw)
    if kind == "expr":  # 연산자와 한 글자 피연산자의 나열: "+ * A B C" == "+*ABC"
        s = re.sub(r"[\s,]", "", raw)
        return s.translate(_OPERATORS).upper()
    if kind == "path":  # "A-C-E-G" == "A C E G" == "aceg"
        return "".join(re.findall(r"[A-Za-z0-9]", raw)).upper() or None
    if kind == "bits":
        s = re.sub(r"\s", "", raw)
        return s if re.fullmatch(r"[01]+", s) else None
    if kind == "hex":
        s = re.sub(r"\s", "", raw)
        s = re.sub(r"^0[xX]", "", s)
        s = re.sub(r"(?<=[0-9A-Fa-f])[hH]$", "", s)
        return int(s, 16) if re.fullmatch(r"[0-9A-Fa-f]+", s) else None
    if kind == "int_list":
        nums = re.findall(r"-?\d+", raw.replace(",", " "))
        return [int(n) for n in nums] or None
    if kind == "output":  # 줄 끝 공백과 마지막 줄바꿈은 화면에서 안 보이므로 무시한다
        return _screen(raw)
    if kind == "choice":
        return raw
    raise ValueError(f"unknown kind: {kind}")


def expected(field: AnswerField):
    """정답을 normalize 결과와 같은 모양으로 바꾼다."""
    a = field.answer
    if field.kind == "decimal":
        return Fraction(str(a)) if not isinstance(a, Fraction) else a
    if field.kind in ("expr", "path"):
        return "".join(a).upper()
    if field.kind == "int_list":
        return list(a)
    if field.kind == "output":
        return _screen(a)
    return a


def display(field: AnswerField) -> str:
    if field.display is not None:
        return field.display
    a = field.answer
    if field.kind == "expr":
        return " ".join(a)
    if field.kind == "path":
        return "-".join(a)
    if field.kind == "int_list":
        return ", ".join(str(x) for x in a)
    if field.kind == "hex":
        return f"{a:02X}"
    if field.kind == "output":
        return _screen(a)
    if field.kind == "decimal":
        return str(float(a)) if isinstance(a, Fraction) else str(a)
    return str(a)


def is_correct(field: AnswerField, raw: str) -> bool:
    got = normalize(field.kind, raw)
    if got is None:
        return False
    want = expected(field)
    if field.kind == "decimal":
        return abs(got - want) <= Fraction(5, 1000)
    return got == want


def grade(problem: Problem, answers: dict[str, str]) -> dict:
    results = []
    for f in problem.fields:
        raw = answers.get(f.id, "") or ""
        results.append({
            "id": f.id,
            "label": f.label,
            "your_answer": raw.strip(),
            "correct": is_correct(f, raw),
            "correct_answer": display(f),
        })
    right = sum(r["correct"] for r in results)
    return {
        "problem_id": problem.id,
        "correct": right == len(results),
        "correct_count": right,
        "total_count": len(results),
        "fields": results,
        "solution": problem.solution,
    }
