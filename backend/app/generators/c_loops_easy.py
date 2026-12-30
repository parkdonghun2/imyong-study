"""C 반복문 기초. 템플릿은 c_loops.py 에 있다."""
from . import c_loops

KEY = "c_loops_easy"
TITLE = "C 반복문 기초"
AREA_ID = c_loops.AREA_ID


def generate(seed: int):
    return c_loops.build(KEY, TITLE, c_loops.EASY, seed)
