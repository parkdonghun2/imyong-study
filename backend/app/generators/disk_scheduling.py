"""디스크 스케줄링 (운영체제 > 입출력 관리)."""
from __future__ import annotations

import random

from .base import Ambiguous, AnswerField, Problem, bullet_list, text

KEY = "disk_scheduling"
TITLE = "디스크 스케줄링"
AREA_ID = "os.io"

ALGORITHMS = ["FCFS", "SSTF", "SCAN", "C-SCAN", "LOOK", "C-LOOK"]


def service(algo: str, head: int, queue: list[int], max_cyl: int, direction: str = "up"):
    """(처리 순서, 헤드가 멈추는 위치들, 총 이동 거리)를 돌려준다.

    direction: "up" 은 실린더 번호가 커지는 방향, "down" 은 작아지는 방향.
    SCAN/C-SCAN 은 진행 방향의 마지막 실린더까지 간다.
    C-SCAN/C-LOOK 에서 되돌아가는 이동도 거리에 넣는다.
    """
    upper = sorted(r for r in queue if r >= head)
    lower = sorted(r for r in queue if r < head)
    if direction == "up":
        ahead, behind_far_first, behind_near_first = upper, lower, lower[::-1]
        end, start = max_cyl, 0
    else:
        ahead, behind_far_first, behind_near_first = lower[::-1], upper[::-1], upper
        end, start = 0, max_cyl

    if algo == "FCFS":
        stops = list(queue)
    elif algo == "SSTF":
        stops, pos, rest = [], head, list(queue)
        while rest:
            rest.sort(key=lambda r: abs(r - pos))
            if len(rest) > 1 and abs(rest[0] - pos) == abs(rest[1] - pos):
                raise Ambiguous("SSTF 에서 거리가 같은 요청이 둘")
            pos = rest.pop(0)
            stops.append(pos)
    elif algo == "SCAN":
        stops = ahead + ([end] if behind_near_first else []) + behind_near_first
    elif algo == "C-SCAN":
        stops = ahead + ([end, start] if behind_far_first else []) + behind_far_first
    elif algo == "LOOK":
        stops = ahead + behind_near_first
    elif algo == "C-LOOK":
        stops = ahead + behind_far_first
    else:
        raise ValueError(algo)

    requested = set(queue)
    order = [s for s in stops if s in requested]
    # 끝 실린더에 요청이 있으면 같은 위치가 두 번 나오므로 정리한다.
    path = [head]
    for s in stops:
        if s != path[-1]:
            path.append(s)
    total = sum(abs(b - a) for a, b in zip(path, path[1:]))
    return order, path, total


def random_params(rng: random.Random) -> dict:
    while True:
        max_cyl = rng.choice([99, 199, 199, 299])
        head = rng.randint(max_cyl // 4, max_cyl * 3 // 4)
        n = rng.choice([6, 7, 8])
        queue = rng.sample([c for c in range(1, max_cyl) if c != head], n)
        if sum(r > head for r in queue) < 2 or sum(r < head for r in queue) < 2:
            continue
        algos = rng.sample(ALGORITHMS, 2)
        direction = rng.choice(["up", "down"])
        try:
            for a in algos:
                service(a, head, queue, max_cyl, direction)
        except Ambiguous:
            continue
        return {"max_cyl": max_cyl, "head": head, "queue": queue, "algos": algos,
                "direction": direction, "kth": rng.choice([n, n, 2, 3, n - 1])}


def build(params: dict, seed: int = 0) -> Problem:
    max_cyl, head, queue = params["max_cyl"], params["head"], params["queue"]
    a1, a2 = params["algos"]
    direction, k = params["direction"], params["kth"]
    n = len(queue)
    dir_text = "커지는" if direction == "up" else "작아지는"

    conditions = [
        f"디스크의 실린더 번호는 0~{max_cyl}이다.",
        f"현재 헤드는 {head}번 실린더에 있고, 실린더 번호가 {dir_text} 방향으로 이동하고 있다.",
        f"요청 큐에는 도착순으로 다음 요청 {n}개가 있다: {', '.join(map(str, queue))}",
        "처리 중 새로운 요청은 도착하지 않는다.",
        "헤드 이동 거리는 이동한 실린더 수이다.",
    ]
    used = {a1, a2}
    to_end = [a for a in (a1, a2) if a in ("SCAN", "C-SCAN")]
    if to_end:
        subject = "SCAN과 C-SCAN은" if len(to_end) == 2 else f"{to_end[0]}은"
        conditions.append(f"{subject} 진행 방향의 마지막 실린더까지 이동한다.")
    if "C-SCAN" in used:
        conditions.append("C-SCAN은 끝에 닿으면 반대쪽 끝 실린더로 돌아가 같은 방향으로 처리하며, 돌아가는 이동도 헤드 이동 거리에 포함한다.")
    if "C-LOOK" in used:
        conditions.append("C-LOOK은 진행 방향의 마지막 요청을 처리한 뒤 반대쪽에서 가장 먼 요청으로 돌아가 같은 방향으로 처리하며, 돌아가는 이동도 헤드 이동 거리에 포함한다.")

    order1, path1, total1 = service(a1, head, queue, max_cyl, direction)
    order2, path2, total2 = service(a2, head, queue, max_cyl, direction)
    kth_text = "가장 마지막으로" if k == n else f"{k}번째로"

    fields = [
        AnswerField("kth", f"{a1} 스케줄링에서 {kth_text} 처리되는 요청의 실린더 번호", "int", order1[k - 1]),
        AnswerField("total1", f"{a1} 스케줄링에서 요청을 모두 처리하기까지의 총 헤드 이동 거리", "int", total1),
        AnswerField("total2", f"{a2} 스케줄링에서 요청을 모두 처리하기까지의 총 헤드 이동 거리", "int", total2),
    ]

    def explain(algo, order, path, total):
        moves = [abs(b - a) for a, b in zip(path, path[1:])]
        return bullet_list(f"{algo}", [
            "처리 순서: " + " → ".join(map(str, order)),
            "헤드 위치: " + " → ".join(map(str, path)),
            "이동 거리: " + " + ".join(map(str, moves)) + f" = {total}",
        ])

    return Problem(
        generator=KEY, seed=seed, title=TITLE, area_id=AREA_ID,
        blocks=[text("다음은 디스크의 현재 상태이다. 조건을 보고 물음에 답하시오."),
                bullet_list("조건", conditions)],
        fields=fields,
        solution=[explain(a1, order1, path1, total1), explain(a2, order2, path2, total2)],
    )


def generate(seed: int) -> Problem:
    return build(random_params(random.Random(seed)), seed)
