"""이진 트리 순회 (데이터구조 > 트리)."""
from __future__ import annotations

import random

from .base import AnswerField, Problem, bullet_list, text, tree

KEY = "tree_traversal"
TITLE = "이진 트리 순회"
AREA_ID = "ds.tree"


def node(label: str, left: dict | None = None, right: dict | None = None) -> dict:
    return {"label": label, "left": left, "right": right}


def preorder(n: dict | None) -> list[str]:
    return [] if n is None else [n["label"]] + preorder(n["left"]) + preorder(n["right"])


def inorder(n: dict | None) -> list[str]:
    return [] if n is None else inorder(n["left"]) + [n["label"]] + inorder(n["right"])


def postorder(n: dict | None) -> list[str]:
    return [] if n is None else postorder(n["left"]) + postorder(n["right"]) + [n["label"]]


def _expression(rng: random.Random, operands: list[str]) -> dict:
    if len(operands) == 1:
        return node(operands[0])
    cut = rng.randint(1, len(operands) - 1)
    return node(rng.choice("+-*/"), _expression(rng, operands[:cut]), _expression(rng, operands[cut:]))


def _plain(rng: random.Random, count: int) -> dict:
    """무작위 순서로 이진 탐색 트리에 넣어 모양을 만든 뒤, 이름은 섞어서 붙인다."""
    keys = rng.sample(range(count), count)
    labels = rng.sample([chr(ord("A") + i) for i in range(count)], count)
    root = None
    for k in keys:
        new = {"key": k, "label": labels[k], "left": None, "right": None}
        if root is None:
            root = new
            continue
        cur = root
        while True:
            side = "left" if k < cur["key"] else "right"
            if cur[side] is None:
                cur[side] = new
                break
            cur = cur[side]

    def strip(n):
        return None if n is None else node(n["label"], strip(n["left"]), strip(n["right"]))

    return strip(root)


def _height(n: dict | None) -> int:
    return 0 if n is None else 1 + max(_height(n["left"]), _height(n["right"]))


def random_params(rng: random.Random) -> dict:
    while True:
        if rng.random() < 0.6:
            count = rng.choice([4, 5, 5, 6])
            root = _expression(rng, [chr(ord("A") + i) for i in range(count)])
            kind = "expression"
        else:
            root = _plain(rng, rng.choice([6, 7, 8]))
            kind = "plain"
        if 3 <= _height(root) <= 5:
            return {"kind": kind, "root": root}


def build(params: dict, seed: int = 0) -> Problem:
    root, kind = params["root"], params["kind"]
    pre, ino, post = preorder(root), inorder(root), postorder(root)
    hint = "예: + A B (띄어 써도 되고 붙여 써도 됩니다)"
    if kind == "expression":
        intro = "다음 수식 트리(expression tree)를 순회한 결과를 쓰시오."
        fields = [
            AnswerField("pre", "전위 순회 결과", "expr", pre, hint=hint),
            AnswerField("post", "후위 순회 결과", "expr", post, hint=hint),
        ]
    else:
        intro = "다음 이진 트리를 순회한 결과를 쓰시오."
        fields = [
            # 이름만 나열하므로 "A-B-C", "A→B→C" 처럼 써도 맞게 채점한다.
            AnswerField("pre", "전위 순회 결과", "path", pre, hint="예: A B C", display=" ".join(pre)),
            AnswerField("in", "중위 순회 결과", "path", ino, hint="예: A B C", display=" ".join(ino)),
            AnswerField("post", "후위 순회 결과", "path", post, hint="예: A B C", display=" ".join(post)),
        ]
    notes = [
        "전위 순회: 루트 → 왼쪽 서브트리 → 오른쪽 서브트리 = " + " ".join(pre),
        "중위 순회: 왼쪽 서브트리 → 루트 → 오른쪽 서브트리 = " + " ".join(ino),
        "후위 순회: 왼쪽 서브트리 → 오른쪽 서브트리 → 루트 = " + " ".join(post),
    ]
    return Problem(
        generator=KEY, seed=seed, title=TITLE, area_id=AREA_ID,
        blocks=[text(intro), tree(root)],
        fields=fields,
        solution=[bullet_list("순회 방법과 결과", notes)],
    )


def generate(seed: int) -> Problem:
    return build(random_params(random.Random(seed)), seed)
