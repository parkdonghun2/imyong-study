// 백엔드(FastAPI)와 주고받는 자료 모양과 호출 함수.

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type TreeNode = { label: string; left: TreeNode | null; right: TreeNode | null };

export type Block =
  | { type: "text"; text: string }
  | { type: "list"; title: string; items: string[] }
  | { type: "table"; caption: string; headers: string[]; rows: string[][] }
  | { type: "tree"; caption: string; root: TreeNode; edgeLabels: boolean };

export type FieldKind = "int" | "decimal" | "expr" | "path" | "bits" | "hex" | "int_list" | "choice";

export type Field = { id: string; label: string; kind: FieldKind; hint: string; options?: string[] };

export type Problem = {
  id: string;
  generator: string;
  seed: number;
  title: string;
  area_id: string;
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

export type Area = { id: string; name: string; elements: string[]; generators: GeneratorInfo[] };

export type Subject = {
  id: string;
  name: string;
  category: string;
  areas: Area[];
  generator_count: number;
};

export type Curriculum = {
  exam: { id: string; name: string };
  source: string;
  subjects: Subject[];
  generators: GeneratorInfo[];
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

export type Stats = { streak_days: number; today_count: number; review_count: number };

export function getStats() {
  return request<Stats>("/api/stats");
}

export function createSession(options: { generator?: string; area_id?: string; review?: boolean; count?: number }) {
  return request<{ problems: Problem[] }>("/api/sessions", {
    method: "POST",
    body: JSON.stringify({ count: 5, ...options }),
  });
}

export function gradeProblem(problem: Problem, answers: Record<string, string>) {
  return request<GradeResult>("/api/grade", {
    method: "POST",
    body: JSON.stringify({ generator: problem.generator, seed: problem.seed, answers }),
  });
}
