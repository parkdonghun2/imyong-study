"""임용 학습 도우미 API."""
from __future__ import annotations

import os
import random
import secrets

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import curriculum, generators, grading, records

app = FastAPI(title="임용 학습 도우미 API", version="0.1.0")

origins = [o.strip() for o in os.environ.get("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])

MAX_SEED = 2**31


class SessionRequest(BaseModel):
    generator: str | None = None  # 문제 유형 하나만 연습
    area_id: str | None = None    # 영역 하나만 연습
    review: bool = False          # 틀린 문제 복습(유형·영역은 보지 않는다)
    count: int = Field(default=5, ge=1, le=10)


class GradeRequest(BaseModel):
    generator: str
    seed: int = Field(ge=0, lt=MAX_SEED)
    answers: dict[str, str]


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/curriculum")
def get_curriculum() -> dict:
    return curriculum.with_generators()


def _pick_keys(req: SessionRequest) -> list[str]:
    if req.generator:
        if req.generator not in generators.REGISTRY:
            raise HTTPException(404, "없는 문제 유형입니다.")
        return [req.generator]
    if req.area_id:
        keys = [g["key"] for g in generators.catalog() if g["area_id"] == req.area_id]
        if not keys:
            raise HTTPException(404, "이 영역에는 아직 문제가 없습니다.")
        return keys
    return list(generators.REGISTRY)


@app.post("/api/sessions")
def create_session(req: SessionRequest) -> dict:
    """짧은 학습 세션 하나를 만든다. 여러 유형이면 골고루 섞는다."""
    if req.review:
        wrong = records.to_review()[:req.count]
        if not wrong:
            raise HTTPException(404, "복습할 문제가 없어요. 틀린 문제가 생기면 여기에 모여요.")
        return {"problems": [generators.generate(key, seed).public() for key, seed in wrong]}
    keys = _pick_keys(req)
    rng = random.Random(secrets.randbits(64))
    rng.shuffle(keys)
    problems = [generators.generate(keys[i % len(keys)], secrets.randbelow(MAX_SEED)).public()
                for i in range(req.count)]
    return {"problems": problems}


@app.get("/api/problems/{generator}/{seed}")
def get_problem(generator: str, seed: int) -> dict:
    if generator not in generators.REGISTRY or not 0 <= seed < MAX_SEED:
        raise HTTPException(404, "없는 문제입니다.")
    return generators.generate(generator, seed).public()


@app.post("/api/grade")
def grade(req: GradeRequest) -> dict:
    if req.generator not in generators.REGISTRY:
        raise HTTPException(404, "없는 문제 유형입니다.")
    problem = generators.generate(req.generator, req.seed)
    result = grading.grade(problem, req.answers)
    records.add(req.generator, req.seed, result)
    return result


@app.get("/api/stats")
def get_stats() -> dict:
    """연속 학습일, 오늘 푼 문제 수, 복습할 문제 수."""
    return records.stats()
