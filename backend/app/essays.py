"""서술형 문항. 내용은 data/essays.json 에 있다(기출 원문이 아니라 새로 만든 문항이다)."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "essays.json"


@lru_cache
def load() -> dict[str, dict]:
    return {e["id"]: e for e in json.loads(DATA.read_text(encoding="utf-8"))}


def total_points(essay: dict) -> int:
    return sum(c["points"] for c in essay["criteria"])


def catalog() -> list[dict]:
    return [{"id": e["id"], "title": e["title"], "area_id": e["area_id"]} for e in load().values()]


def public(essay: dict) -> dict:
    """풀기 전에 보내는 모양. 채점 기준과 모범답안은 답이 드러나므로 뺀다."""
    return {"id": essay["id"], "title": essay["title"], "area_id": essay["area_id"],
            "question": essay["question"], "total": total_points(essay)}


def answer_key(essay: dict) -> dict:
    return {"criteria": essay["criteria"], "model_answer": essay["model_answer"], "source": essay["source"]}
