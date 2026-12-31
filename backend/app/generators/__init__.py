"""문제 생성기 등록부. 새 유형은 모듈을 만들고 여기 MODULES 에 넣으면 된다."""
from __future__ import annotations

from . import c_arrays_drill, c_arrays_hard, c_loops_drill, c_loops_easy, c_loops_hard, cache_mapping, cpm, disk_scheduling, huffman, tree_traversal
from .base import Problem

MODULES = [disk_scheduling, huffman, cpm, tree_traversal, cache_mapping, c_loops_drill, c_loops_easy, c_loops_hard,
           c_arrays_drill, c_arrays_hard]
REGISTRY = {m.KEY: m for m in MODULES}


def generate(key: str, seed: int) -> Problem:
    return REGISTRY[key].generate(seed)


def catalog() -> list[dict]:
    return [{"key": m.KEY, "title": m.TITLE, "area_id": m.AREA_ID} for m in MODULES]
