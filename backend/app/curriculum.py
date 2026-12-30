"""단원 지도. 과목·영역 정보는 data/curriculum.json 에 있고, 코드에는 들어 있지 않다.
다른 시험으로 넓힐 때는 이 데이터 파일을 바꾸거나 더하면 된다.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from . import essays, generators

DATA = Path(__file__).resolve().parent.parent / "data" / "curriculum.json"


@lru_cache
def load() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def with_generators() -> dict:
    """영역마다 풀 수 있는 문제 유형과 서술형 문항을 붙여서 돌려준다."""
    doc = load()
    by_area: dict[str, list[dict]] = {}
    for g in generators.catalog():
        by_area.setdefault(g["area_id"], []).append({"key": g["key"], "title": g["title"]})
    essays_by_area: dict[str, list[dict]] = {}
    for e in essays.catalog():
        essays_by_area.setdefault(e["area_id"], []).append({"id": e["id"], "title": e["title"]})
    subjects = []
    for s in doc["subjects"]:
        areas = [{**a, "generators": by_area.get(a["id"], []),
                  "essays": essays_by_area.get(a["id"], [])} for a in s["areas"]]
        subjects.append({**s, "areas": areas,
                         "generator_count": sum(len(a["generators"]) for a in areas),
                         "essay_count": sum(len(a["essays"]) for a in areas)})
    return {"exam": doc["exam"], "source": doc["source"], "subjects": subjects,
            "generators": generators.catalog()}


def area_ids() -> set[str]:
    return {a["id"] for s in load()["subjects"] for a in s["areas"]}
