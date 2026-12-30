"""임용 학습 도우미 API."""
from __future__ import annotations

import os
import random
import secrets

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import ai_grader, concepts, curriculum, essays, generators, grading, records

app = FastAPI(title="임용 학습 도우미 API", version="0.1.0")

origins = [o.strip() for o in os.environ.get("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])

MAX_SEED = 2**31


class ProblemRef(BaseModel):
    generator: str
    seed: int = Field(ge=0, lt=MAX_SEED)


class SessionRequest(BaseModel):
    generator: str | None = None  # 문제 유형 하나만 연습
    area_id: str | None = None    # 영역 하나만 연습
    topic: str | None = None      # 유형 안의 주제 하나만 연습(주제가 있는 유형만)
    problems: list[ProblemRef] | None = Field(default=None, min_length=1, max_length=10)  # 고른 문제를 그대로 다시 낸다
    count: int = Field(default=5, ge=1, le=10)


class GradeRequest(BaseModel):
    generator: str
    seed: int = Field(ge=0, lt=MAX_SEED)
    answers: dict[str, str]


class EssayAnswer(BaseModel):
    answer: str = Field(max_length=ai_grader.MAX_ANSWER_CHARS)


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
    if req.problems:
        if any(p.generator not in generators.REGISTRY for p in req.problems):
            raise HTTPException(404, "없는 문제 유형입니다.")
        return {"problems": [generators.generate(p.generator, p.seed).public() for p in req.problems]}
    keys = _pick_keys(req)
    if req.topic:
        module = generators.REGISTRY[keys[0]]
        if not req.generator or req.topic not in getattr(module, "TOPICS", {}):
            raise HTTPException(404, "없는 주제입니다.")
        return {"problems": [module.generate(s).public() for s in module.topic_seeds(req.topic, secrets.randbelow)]}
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


@app.get("/api/review")
def review() -> dict:
    """틀렸던 문제 목록. 어떤 문제인지 알아볼 수 있게 본문도 함께 보낸다(정답은 뺀다)."""
    return {"items": [{**p, "problem": generators.generate(p["generator"], p["seed"]).public()}
                      for p in records.wrong_problems()]}


@app.get("/api/concepts")
def list_concepts() -> dict:
    return {"concepts": concepts.catalog()}


@app.get("/api/concepts/{concept_id}")
def get_concept(concept_id: str) -> dict:
    if concept_id not in concepts.load():
        raise HTTPException(404, "없는 개념입니다.")
    return concepts.load()[concept_id]


def _essay(essay_id: str) -> dict:
    essay = essays.load().get(essay_id)
    if essay is None:
        raise HTTPException(404, "없는 서술형 문항입니다.")
    return essay


@app.get("/api/essays")
def list_essays() -> dict:
    return {"essays": essays.catalog()}


@app.get("/api/essays/{essay_id}")
def get_essay(essay_id: str) -> dict:
    return {"essay": essays.public(_essay(essay_id)), "ai": ai_grader.status()}


@app.get("/api/essays/{essay_id}/key")
def get_essay_key(essay_id: str) -> dict:
    """채점 기준과 모범답안. AI 채점을 못 쓸 때 스스로 확인하는 용도다."""
    return essays.answer_key(_essay(essay_id))


@app.post("/api/essays/{essay_id}/grade")
def grade_essay(essay_id: str, req: EssayAnswer) -> dict:
    essay = _essay(essay_id)
    answer = req.answer.strip()
    if not answer:
        raise HTTPException(400, "답안을 쓴 뒤에 채점해 주세요.")
    try:
        return ai_grader.grade(essay, answer)
    except ai_grader.Unavailable as e:
        raise HTTPException(503, str(e)) from e


@app.get("/api/stats")
def get_stats() -> dict:
    """연속 학습일, 오늘 푼 문제 수, 복습할 문제 수."""
    return records.stats()
