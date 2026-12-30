"""개념 학습 내용. data/concepts.json 에는 코드만 적어 두고, 실행 과정은 c_tracer 로 만든다.

parts 의 id 는 drill 유형의 주제 이름과 같아야 한다. 그래야 개념 하나를 보고 그 개념의 문제만 풀 수 있다.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .c_tracer import trace

DATA = Path(__file__).resolve().parent.parent / "data" / "concepts.json"


def _part(p: dict) -> dict:
    result = trace("\n".join(p["code"]))
    return {**p, "syntax": "\n".join(p["syntax"]), "code": result["code"], "steps": result["steps"]}


@lru_cache
def load() -> dict[str, dict]:
    return {c["id"]: {**c, "parts": [_part(p) for p in c["parts"]]}
            for c in json.loads(DATA.read_text(encoding="utf-8"))}


def catalog() -> list[dict]:
    return [{k: c[k] for k in ("id", "title", "summary")} for c in load().values()]
