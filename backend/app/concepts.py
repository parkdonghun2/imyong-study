"""개념 학습 내용. data/concepts.json 의 trace 조각은 코드만 적어 두고, 실행 과정은 c_tracer 로 만든다."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from . import generators
from .c_tracer import trace
from .generators.base import trace_block

DATA = Path(__file__).resolve().parent.parent / "data" / "concepts.json"


def _block(b: dict) -> dict:
    if b["type"] == "trace":
        return trace_block(trace("\n".join(b["code"])))
    if b["type"] == "code":
        return {"type": "code", "code": "\n".join(b["code"])}
    return b


@lru_cache
def load() -> dict[str, dict]:
    titles = {g["key"]: g["title"] for g in generators.catalog()}
    out = {}
    for c in json.loads(DATA.read_text(encoding="utf-8")):
        parts = [{"title": p["title"], "blocks": [_block(b) for b in p["blocks"]]} for p in c["parts"]]
        practice = [{**p, "title": titles[p["generator"]]} for p in c["practice"]]
        out[c["id"]] = {**c, "parts": parts, "practice": practice}
    return out


def catalog() -> list[dict]:
    return [{k: c[k] for k in ("id", "title", "summary")} for c in load().values()]
