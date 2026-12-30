"""풀이 기록과 AI 사용 비용. 채점할 때마다 한 줄씩 남겨 틀린 문제 복습과 연속 학습일에 쓴다.

문제 내용은 저장하지 않는다. (generator, seed) 로 다시 만들 수 있기 때문이다.
그래서 생성기의 수치 뽑는 방식을 바꾸면 옛 기록의 seed 는 다른 문제가 된다.
로그인 없이 한 사람이 쓰는 것을 전제로 하고, 날짜는 이 컴퓨터의 현지 날짜를 따른다.
"""
from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path

from . import generators

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "study.sqlite3"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    generator TEXT NOT NULL,
    seed INTEGER NOT NULL,
    correct INTEGER NOT NULL,
    correct_count INTEGER NOT NULL,
    total_count INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS essay_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    essay_id TEXT NOT NULL,
    answer TEXT NOT NULL,
    score REAL NOT NULL,
    total REAL NOT NULL,
    result TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ai_costs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model TEXT NOT NULL,
    cost_usd REAL NOT NULL,
    created_at TEXT NOT NULL
);
"""


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    con = sqlite3.connect(DB_PATH)
    try:
        con.executescript(_SCHEMA)
        with con:  # 오류가 없으면 저장하고, 있으면 되돌린다
            yield con
    finally:
        con.close()


def add(generator: str, seed: int, result: dict, now: datetime | None = None) -> None:
    now = now or datetime.now()
    with _connect() as con:
        con.execute(
            "INSERT INTO attempts (generator, seed, correct, correct_count, total_count, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (generator, seed, int(result["correct"]), result["correct_count"], result["total_count"],
             now.isoformat(timespec="seconds")),
        )


def add_essay(essay_id: str, answer: str, result: dict) -> None:
    with _connect() as con:
        con.execute(
            "INSERT INTO essay_attempts (essay_id, answer, score, total, result, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (essay_id, answer, result["score"], result["total"], json.dumps(result, ensure_ascii=False),
             datetime.now().isoformat(timespec="seconds")),
        )


def add_ai_cost(model: str, cost_usd: float) -> None:
    with _connect() as con:
        con.execute("INSERT INTO ai_costs (model, cost_usd, created_at) VALUES (?, ?, ?)",
                    (model, cost_usd, datetime.now().isoformat(timespec="seconds")))


def ai_cost_today() -> float:
    with _connect() as con:
        return con.execute("SELECT COALESCE(SUM(cost_usd), 0) FROM ai_costs WHERE substr(created_at, 1, 10) = ?",
                           (date.today().isoformat(),)).fetchone()[0]


def wrong_problems() -> list[dict]:
    """한 번이라도 틀린 문제들. 최근에 푼 것부터 돌려준다. solved 는 마지막에 맞혔는지를 뜻한다."""
    with _connect() as con:
        rows = con.execute(
            "SELECT a.generator, a.seed, a.correct, a.created_at, g.wrong_count FROM attempts a JOIN"
            " (SELECT MAX(id) AS last_id, SUM(correct = 0) AS wrong_count FROM attempts GROUP BY generator, seed) g"
            " ON a.id = g.last_id WHERE g.wrong_count > 0 ORDER BY a.id DESC"
        ).fetchall()
    return [{"generator": g, "seed": s, "solved": bool(correct), "last_at": at, "wrong_count": n}
            for g, s, correct, at, n in rows if g in generators.REGISTRY]  # 없어진 유형은 뺀다


def _streak(days: set[date], today: date) -> int:
    """오늘까지 이어진 학습일 수. 오늘 아직 안 풀었으면 어제까지 이어진 날을 센다."""
    day = today if today in days else today - timedelta(days=1)
    count = 0
    while day in days:
        count += 1
        day -= timedelta(days=1)
    return count


def stats(today: date | None = None) -> dict:
    today = today or date.today()
    with _connect() as con:
        per_day = {date.fromisoformat(d): n for d, n in con.execute(
            "SELECT substr(created_at, 1, 10), COUNT(*) FROM"
            " (SELECT created_at FROM attempts UNION ALL SELECT created_at FROM essay_attempts) GROUP BY 1")}
    return {
        "streak_days": _streak(set(per_day), today),
        "today_count": per_day.get(today, 0),
        "review_count": sum(not p["solved"] for p in wrong_problems()),
    }
