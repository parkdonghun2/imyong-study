"""임계 경로 기법 CPM (소프트웨어공학 > 계획 > 일정 계획)."""
from __future__ import annotations

import random

from .base import AnswerField, Problem, bullet_list, table, text

KEY = "cpm"
TITLE = "임계 경로(CPM)"
AREA_ID = "se.plan"

# 활동은 이름순(A, B, C, ...)으로 적고, 선행 활동은 항상 자신보다 앞선 이름이다.
Activities = dict[str, tuple[int, list[str]]]  # 이름 -> (소요 기간, 선행 활동)


def analyze(acts: Activities, delay: dict[str, int] | None = None) -> dict:
    """ES, EF, LS, LF, 여유 시간(ST), 최소 완료 기간, 임계 경로를 계산한다.

    delay 를 주면 해당 활동을 ES 보다 그만큼 늦게 시작시킨다(완료 기간 변화를 볼 때 쓴다).
    """
    delay = delay or {}
    names = sorted(acts)
    succ = {n: [m for m in names if n in acts[m][1]] for n in names}
    es, ef = {}, {}
    for n in names:
        dur, preds = acts[n]
        es[n] = max((ef[p] for p in preds), default=0) + delay.get(n, 0)
        ef[n] = es[n] + dur
    duration = max(ef.values())
    ls, lf = {}, {}
    for n in reversed(names):
        lf[n] = min((ls[s] for s in succ[n]), default=duration)
        ls[n] = lf[n] - acts[n][0]
    slack = {n: ls[n] - es[n] for n in names}

    paths: list[list[str]] = []

    def extend(path):
        last = path[-1]
        nexts = [s for s in succ[last] if slack[s] == 0 and es[s] == ef[last]]
        if not succ[last]:
            if ef[last] == duration:
                paths.append(path)
            return
        for s in nexts:
            extend(path + [s])

    for n in names:
        if not acts[n][1] and slack[n] == 0:
            extend([n])
    return {"es": es, "ef": ef, "ls": ls, "lf": lf, "slack": slack, "duration": duration,
            "critical_paths": paths, "ends": [n for n in names if not succ[n]]}


def _ancestors(acts: Activities, name: str) -> set[str]:
    seen: set[str] = set()
    stack = list(acts[name][1])
    while stack:
        p = stack.pop()
        if p not in seen:
            seen.add(p)
            stack.extend(acts[p][1])
    return seen


def random_params(rng: random.Random) -> dict:
    while True:
        n = rng.choice([6, 7, 7, 8])
        names = [chr(ord("A") + i) for i in range(n)]
        acts: Activities = {}
        for i, name in enumerate(names):
            dur = rng.randint(2, 8)
            if i < 2:
                preds: list[str] = []
            else:
                pool = names[max(0, i - 4): i]
                preds = rng.sample(pool, min(len(pool), rng.choice([1, 1, 2])))
                # 다른 선행 활동의 선행이기도 한 것은 군더더기이므로 뺀다.
                preds = sorted(p for p in preds
                               if not any(p in _ancestors(acts, q) for q in preds if q != p))
            acts[name] = (dur, preds)
        r = analyze(acts)
        if len(r["critical_paths"]) != 1 or not 1 <= len(r["ends"]) <= 3:
            continue
        loose = [x for x in names if r["slack"][x] > 0]
        if len(loose) < 2:
            continue
        slack_of, delayed = rng.sample(loose, 2)
        s = r["slack"][delayed]
        days = s + rng.choice([1, 2]) if rng.random() < 0.7 else rng.randint(1, s)
        return {"acts": acts, "slack_of": slack_of, "delayed": delayed, "delay_days": days}


def build(params: dict, seed: int = 0) -> Problem:
    acts: Activities = params["acts"]
    x, y, d = params["slack_of"], params["delayed"], params["delay_days"]
    r = analyze(acts)
    names = sorted(acts)
    after = analyze(acts, {y: d})["duration"]
    ends = r["ends"]
    end_text = (f"{ends[0]}가 끝나면" if len(ends) == 1
                else ", ".join(ends[:-1]) + f"와 {ends[-1]}가 모두 끝나야")

    fields = [
        AnswerField("duration", "프로젝트의 최소 완료 기간(일)", "int", r["duration"]),
        AnswerField("path", "임계 경로", "path", r["critical_paths"][0], hint="예: A-C-E"),
        AnswerField("slack", f"활동 {x}의 ST(여유 시간)", "int", r["slack"][x]),
        AnswerField("delayed", f"활동 {y}가 ES 대비 {d}일 늦게 시작할 때 프로젝트의 최소 완료 기간(일)", "int", after),
    ]
    sy = r["slack"][y]
    if d > sy:
        delay_note = f"활동 {y}의 ST는 {sy}일이므로 {d}일 늦으면 {d} - {sy} = {d - sy}일이 넘친다. 완료 기간은 {r['duration']} + {d - sy} = {after}일이다."
    else:
        delay_note = f"활동 {y}의 ST는 {sy}일이므로 {d}일 늦어도 여유 시간 안이다. 완료 기간은 그대로 {after}일이다."

    return Problem(
        generator=KEY, seed=seed, title=TITLE, area_id=AREA_ID,
        blocks=[
            text("다음 활동 목록으로 소프트웨어 개발 프로젝트의 일정을 계획하려고 한다. 조건을 보고 물음에 답하시오."),
            table(["활동", "소요 기간(일)", "선행 활동"],
                  [[n, acts[n][0], ", ".join(acts[n][1]) or "없음"] for n in names]),
            bullet_list("조건", [
                "임계 경로(critical path)는 시작에서 종료까지의 작업 경로 중 활동 시간의 합이 가장 긴 경로이며, 그 합이 최소 완료 기간이다.",
                f"프로젝트는 {end_text} 종료된다.",
                "ES는 활동을 가장 빨리 시작할 수 있는 시간, LS는 프로젝트를 늦추지 않고 활동을 가장 늦게 시작할 수 있는 시간이다.",
                "ST(여유 시간)는 LS - ES이다.",
            ]),
        ],
        fields=fields,
        solution=[
            text("앞에서부터 ES와 EF(= ES + 소요 기간)를 구하고, 뒤에서부터 LF와 LS(= LF - 소요 기간)를 구한다."),
            table(["활동", "기간", "ES", "EF", "LS", "LF", "ST"],
                  [[n, acts[n][0], r["es"][n], r["ef"][n], r["ls"][n], r["lf"][n], r["slack"][n]] for n in names]),
            text(f"최소 완료 기간은 EF의 최댓값인 {r['duration']}일이고, ST가 0인 활동을 이은 "
                 f"{'-'.join(r['critical_paths'][0])}가 임계 경로이다."),
            text(delay_note),
        ],
    )


def generate(seed: int) -> Problem:
    return build(random_params(random.Random(seed)), seed)
