// 백엔드(FastAPI)와 주고받는 자료 모양과 호출 함수.

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type TreeNode = { label: string; left: TreeNode | null; right: TreeNode | null };

export type TraceStep = { line: number; note: string; vars: { name: string; value: string }[]; out: string };

export type Block =
  | { type: "text"; text: string }
  | { type: "list"; title: string; items: string[] }
  | { type: "table"; caption: string; headers: string[]; rows: string[][] }
  | { type: "tree"; caption: string; root: TreeNode; edgeLabels: boolean }
  | { type: "code"; code: string }
  | { type: "trace"; code: string; steps: TraceStep[] };

export type FieldKind = "int" | "decimal" | "expr" | "path" | "bits" | "hex" | "int_list" | "choice" | "output";

export type Field = { id: string; label: string; kind: FieldKind; hint: string; options?: string[] };

export type Problem = {
  id: string;
  generator: string;
  seed: number;
  title: string;
  area_id: string;
  concept_id: string | null;
  concept_part: string | null;
  blocks: Block[];
  fields: Field[];
};

export type FieldResult = {
  id: string;
  label: string;
  your_answer: string;
  correct: boolean;
  correct_answer: string;
};

export type GradeResult = {
  problem_id: string;
  correct: boolean;
  correct_count: number;
  total_count: number;
  fields: FieldResult[];
  solution: Block[];
};

export type GeneratorInfo = { key: string; title: string; area_id?: string };

export type EssayInfo = { id: string; title: string };

export type Area = { id: string; name: string; elements: string[]; generators: GeneratorInfo[]; essays: EssayInfo[] };

export type Subject = {
  id: string;
  name: string;
  category: string;
  areas: Area[];
  generator_count: number;
  essay_count: number;
};

export type Curriculum = {
  exam: { id: string; name: string };
  source: string;
  subjects: Subject[];
  generators: GeneratorInfo[];
};

export type Essay = { id: string; title: string; area_id: string; question: string; total: number };

export type ConceptInfo = { id: string; title: string; summary: string };

export type ConceptPart = {
  id: string;
  title: string;
  book: string;
  syntax: string;
  read: string;
  watch: string[];
  code: string;
  steps: TraceStep[];
};

export type Concept = ConceptInfo & {
  why: string;
  book: string;
  parts: ConceptPart[];
  drill: string; // 개념 하나만 연습하는 문제 유형. parts 의 id 를 주제로 받는다
  practice: { generator: string; label: string }[];
};

export type AiStatus = { ready: boolean; reason: string; spent_today_usd: number; daily_limit_usd: number };

export type EssayLevel = "full" | "partial" | "none";

export type EssayKey = {
  criteria: { id: string; points: number; text: string }[];
  model_answer: string;
  source: string;
};

export type EssayResult = {
  score: number;
  total: number;
  criteria: { id: string; text: string; points: number; level: EssayLevel; earned: number; comment: string }[];
  feedback: string;
  model_answer: string;
  source: string;
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new Error("서버에 연결하지 못했어요. 백엔드가 켜져 있는지 확인해 주세요.");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(typeof body?.detail === "string" ? body.detail : `요청에 실패했어요. (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export function getCurriculum() {
  return request<Curriculum>("/api/curriculum");
}

export function getConcepts() {
  return request<{ concepts: ConceptInfo[] }>("/api/concepts");
}

export function getConcept(id: string) {
  return request<Concept>(`/api/concepts/${encodeURIComponent(id)}`);
}

export type Stats = { streak_days: number; today_count: number; review_count: number };

export function getStats() {
  return request<Stats>("/api/stats");
}

export type ProblemRef = { generator: string; seed: number };

export type ReviewItem = ProblemRef & { solved: boolean; last_at: string; wrong_count: number; problem: Problem };

export function getReview() {
  return request<{ items: ReviewItem[] }>("/api/review");
}

export function createSession(options: { generator?: string; area_id?: string; topic?: string; problems?: ProblemRef[]; count?: number }) {
  return request<{ problems: Problem[] }>("/api/sessions", {
    method: "POST",
    body: JSON.stringify({ count: 5, ...options }),
  });
}

export function getEssay(id: string) {
  return request<{ essay: Essay; ai: AiStatus }>(`/api/essays/${encodeURIComponent(id)}`);
}

export function getEssayKey(id: string) {
  return request<EssayKey>(`/api/essays/${encodeURIComponent(id)}/key`);
}

export function gradeEssay(id: string, answer: string) {
  return request<EssayResult>(`/api/essays/${encodeURIComponent(id)}/grade`, {
    method: "POST",
    body: JSON.stringify({ answer }),
  });
}

export function gradeProblem(problem: Problem, answers: Record<string, string>) {
  return request<GradeResult>("/api/grade", {
    method: "POST",
    body: JSON.stringify({ generator: problem.generator, seed: problem.seed, answers }),
  });
}
