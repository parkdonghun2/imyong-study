"""문제 생성기 공통 자료형.

생성기는 seed 하나로 문제를 만든다. 같은 seed 는 항상 같은 문제를 만들기 때문에
채점할 때 문제를 저장해 두지 않고 seed 로 다시 만들어 정답과 비교한다.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class Ambiguous(Exception):
    """정답이 하나로 정해지지 않는 수치 조합. 생성기는 이런 조합을 버리고 다시 뽑는다."""


@dataclass
class AnswerField:
    id: str
    label: str
    kind: str  # int | decimal | expr | path | bits | hex | int_list | choice | output
    answer: Any
    hint: str = ""
    options: list[str] | None = None
    display: str | None = None  # 정답을 화면에 보여줄 때 쓰는 글자(없으면 kind 에 맞춰 만든다)

    def public(self) -> dict:
        data = {"id": self.id, "label": self.label, "kind": self.kind, "hint": self.hint}
        if self.options:
            data["options"] = self.options
        return data


@dataclass
class Problem:
    generator: str
    seed: int
    title: str
    area_id: str
    blocks: list[dict]
    fields: list[AnswerField]
    solution: list[dict] = field(default_factory=list)
    concept_id: str | None = None  # 틀렸을 때 돌아가 볼 개념(data/concepts.json 의 id)
    concept_part: str | None = None  # 그 개념 안의 어느 부분인지

    @property
    def id(self) -> str:
        return f"{self.generator}:{self.seed}"

    def public(self) -> dict:
        """화면으로 보내는 모양. 정답과 풀이는 들어가지 않는다."""
        return {
            "id": self.id,
            "generator": self.generator,
            "seed": self.seed,
            "title": self.title,
            "area_id": self.area_id,
            "concept_id": self.concept_id,
            "concept_part": self.concept_part,
            "blocks": self.blocks,
            "fields": [f.public() for f in self.fields],
        }


# 화면에 보여줄 내용 조각 -------------------------------------------------

def text(body: str) -> dict:
    return {"type": "text", "text": body}


def bullet_list(title: str, items: list[str]) -> dict:
    return {"type": "list", "title": title, "items": items}


def table(headers: list[str], rows: list[list[Any]], caption: str = "") -> dict:
    return {"type": "table", "caption": caption, "headers": headers,
            "rows": [[str(c) for c in row] for row in rows]}


def code_block(code: str) -> dict:
    return {"type": "code", "code": code}


def trace_block(result: dict) -> dict:
    """c_tracer.trace 의 결과를 한 줄씩 따라가는 화면으로 보여 준다."""
    return {"type": "trace", "code": result["code"], "steps": result["steps"]}


def tree(root: dict, caption: str = "", edge_labels: bool = False) -> dict:
    """root 는 {"label": str, "left": {...}|None, "right": {...}|None} 모양."""
    return {"type": "tree", "caption": caption, "root": root, "edgeLabels": edge_labels}
