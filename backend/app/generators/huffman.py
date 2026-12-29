"""허프만 코드 (알고리즘 > 알고리즘 설계원리 > 그리디)."""
from __future__ import annotations

import heapq
import random

from .base import Ambiguous, AnswerField, Problem, bullet_list, table, text, tree

KEY = "huffman"
TITLE = "허프만 코드"
AREA_ID = "algo.design"

LABEL_SETS = [list("ABCDEFG"), list("가나다라마바사"), ["월", "화", "수", "목", "금", "토", "일"]]


def build_tree(freqs: list[tuple[str, int]]):
    """빈도가 가장 작은 두 노드를 합치기를 반복한다. 작은 쪽이 왼쪽(0), 큰 쪽이 오른쪽(1).

    돌려주는 값: (root, codes, steps). 빈도가 같은 노드가 겹쳐 트리가 하나로 정해지지 않으면 Ambiguous.
    """
    heap = [(w, i, {"label": label, "weight": w, "left": None, "right": None})
            for i, (label, w) in enumerate(freqs)]
    heapq.heapify(heap)
    counter = len(heap)
    steps = []
    while len(heap) > 1:
        wa, _, a = heapq.heappop(heap)
        wb, _, b = heapq.heappop(heap)
        if wa == wb or (heap and heap[0][0] == wb):
            raise Ambiguous("빈도가 같은 노드가 있어 트리가 여러 가지")
        parent = {"label": None, "weight": wa + wb, "left": a, "right": b}
        steps.append((wa, wb, wa + wb))
        heapq.heappush(heap, (wa + wb, counter, parent))
        counter += 1
    root = heap[0][2]
    codes: dict[str, str] = {}

    def walk(node, prefix):
        if node["label"] is not None:
            codes[node["label"]] = prefix
            return
        walk(node["left"], prefix + "0")
        walk(node["right"], prefix + "1")

    walk(root, "")
    return root, codes, steps


def random_params(rng: random.Random) -> dict:
    while True:
        labels = rng.choice(LABEL_SETS)[: rng.choice([5, 6, 6, 7])]
        weights = rng.sample(range(2, 41), len(labels))
        freqs = list(zip(labels, weights))
        try:
            _, codes, _ = build_tree(freqs)
        except Ambiguous:
            continue
        lengths = {len(c) for c in codes.values()}
        if len(lengths) < 2:
            continue
        longest = rng.choice([s for s, c in codes.items() if len(c) == max(lengths)])
        shortest = rng.choice([s for s, c in codes.items() if len(c) == min(lengths)])
        return {"freqs": freqs, "ask": [longest, shortest]}


def _view(node) -> dict | None:
    if node is None:
        return None
    label = f"{node['label']}({node['weight']})" if node["label"] is not None else str(node["weight"])
    return {"label": label, "left": _view(node["left"]), "right": _view(node["right"])}


def build(params: dict, seed: int = 0) -> Problem:
    freqs = params["freqs"]
    root, codes, steps = build_tree(freqs)
    total_bits = sum(w * len(codes[s]) for s, w in freqs)
    labels = [s for s, _ in freqs]

    fields = [AnswerField(f"code_{i}", f"'{s}'의 허프만 코드", "bits", codes[s], hint="예: 1010")
              for i, s in enumerate(params["ask"])]
    fields.append(AnswerField(
        "total_bits", "빈도수만큼 나오는 모든 문자를 허프만 코드로 나타낼 때 필요한 총 비트 수", "int", total_bits))

    return Problem(
        generator=KEY, seed=seed, title=TITLE, area_id=AREA_ID,
        blocks=[
            text("다음 빈도수 표로 허프만 트리를 만들고 허프만 코드를 구하려고 한다. 조건을 보고 물음에 답하시오."),
            table(["문자"] + labels, [["빈도수"] + [w for _, w in freqs]]),
            bullet_list("조건", [
                "허프만 트리의 각 단말 노드는 문자 하나를 나타내며, 그 문자의 빈도수를 갖는다.",
                "내부 노드의 빈도수는 왼쪽 자식과 오른쪽 자식의 빈도수를 더한 값이다.",
                "내부 노드는 왼쪽 자식의 빈도수가 오른쪽 자식의 빈도수보다 크지 않다.",
                "부모 노드에서 왼쪽 자식으로 내려가면 '0', 오른쪽 자식으로 내려가면 '1'을 부여한다.",
            ]),
        ],
        fields=fields,
        solution=[
            bullet_list("빈도수가 가장 작은 두 노드를 합치기를 반복한다",
                        [f"{a} + {b} = {c}" for a, b, c in steps]),
            tree(_view(root), caption="완성된 허프만 트리 (왼쪽 0, 오른쪽 1)", edge_labels=True),
            table(["문자"] + labels, [["허프만 코드"] + [codes[s] for s in labels]]),
            text("총 비트 수 = " + " + ".join(f"{w}×{len(codes[s])}" for s, w in freqs) + f" = {total_bits}"),
        ],
    )


def generate(seed: int) -> Problem:
    return build(random_params(random.Random(seed)), seed)
