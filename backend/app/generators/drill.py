"""개념 하나씩 연습하는 유형의 공통 부분. 주제마다 템플릿 3개를 쉬운 것부터 둔다.

seed 만 보면 주제와 템플릿을 알 수 있다: seed % 주제 수 = 주제, seed // 주제 수 % 3 = 템플릿.
"""
from __future__ import annotations

import random

from .c_loops import program

LEVELS = 3


def make_code(topics: dict[str, list], seed: int) -> tuple[str, str, str]:
    """(주제, C 코드, 꼭 기억할 점)."""
    topic = list(topics)[seed % len(topics)]
    template = topics[topic][seed // len(topics) % LEVELS]
    body, tip = template(random.Random(seed))
    return topic, program(body), tip


def topic_seeds(topics: dict[str, list], topic: str, randbelow) -> list[int]:
    """주제 하나의 문제 3개를 쉬운 것부터 고른다. randbelow(n) 은 0 이상 n 미만의 수를 돌려준다."""
    block = len(topics) * LEVELS
    first = list(topics).index(topic)
    return [randbelow(10**6) * block + level * len(topics) + first for level in range(LEVELS)]
