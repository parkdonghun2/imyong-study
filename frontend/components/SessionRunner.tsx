"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";
import { createSession, gradeProblem, type Field, type GradeResult, type Problem } from "@/lib/api";
import Blocks from "./Blocks";

type Load =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "ready"; problems: Problem[] };

/**
 * Next.js 는 화면을 떠나도 상태를 남겨 둔다(cacheComponents). 그대로 두면 다시 들어왔을 때 지난 세션의
 * 진행 상태에 새 문제가 섞이므로, 링크로 들어올 때마다 key 를 바꿔 새로 시작한다. 뒤로 가기는 이어서 푼다.
 */
export default function SessionRunner() {
  const { bfcacheId } = useRouter();
  return <Session key={bfcacheId} />;
}

function parsePicked(picked: string) {
  if (!picked) return undefined;
  return picked.split(",").map((p) => {
    const [generator, seed] = p.split(":");
    return { generator, seed: Number(seed) };
  });
}

/** 학습 세션 하나: 문제 → 채점과 풀이 → 다음 문제 → … → 결과. */
function Session() {
  const params = useSearchParams();
  const generator = params.get("generator") ?? undefined;
  const areaId = params.get("area_id") ?? undefined;
  const topic = params.get("topic") ?? undefined;
  const picked = params.get("problems") ?? ""; // 고른 문제들. 예: "cpm:7,huffman:3"

  const [round, setRound] = useState(0); // "다시 하기"를 누르면 새 문제를 받아 온다
  const [load, setLoad] = useState<Load>({ status: "loading" });
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [result, setResult] = useState<GradeResult | null>(null);
  const [history, setHistory] = useState<GradeResult[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;
    createSession({ generator, area_id: areaId, topic, problems: parsePicked(picked) })
      // 뒤로 가기로 돌아오면 이 effect 가 다시 실행된다. 풀던 문제가 있으면 바꾸지 않는다.
      .then(({ problems }) => !ignore && setLoad((prev) => (prev.status === "ready" ? prev : { status: "ready", problems })))
      .catch((e: Error) => !ignore && setLoad((prev) => (prev.status === "ready" ? prev : { status: "error", message: e.message })));
    return () => {
      ignore = true;
    };
  }, [generator, areaId, topic, picked, round]);

  function restart() {
    setLoad({ status: "loading" });
    setIndex(0);
    setAnswers({});
    setResult(null);
    setHistory([]);
    setError("");
    setRound((r) => r + 1);
  }

  if (load.status === "loading") return <p className="py-10 text-center text-slate-500">문제를 준비하는 중이에요…</p>;
  if (load.status === "error")
    return (
      <div className="space-y-4">
        <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-rose-800">
          {load.message}
        </p>
        <Link href="/" className="font-semibold text-indigo-700 hover:underline">
          처음으로 돌아가기
        </Link>
      </div>
    );

  const { problems } = load;
  if (index >= problems.length) return <Summary problems={problems} history={history} picked={picked !== ""} conceptUrl={topic ? `/concept?id=${problems[0].concept_id}&part=${topic}` : null} onRestart={restart} />;

  const problem = problems[index];
  const isLast = index === problems.length - 1;

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (result || submitting) return;
    setSubmitting(true);
    setError("");
    try {
      const graded = await gradeProblem(problem, answers);
      setResult(graded);
      setHistory((h) => [...h, graded]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "채점하지 못했어요.");
    } finally {
      setSubmitting(false);
    }
  }

  function next() {
    setIndex((i) => i + 1);
    setAnswers({});
    setResult(null);
    window.scrollTo({ top: 0 });
  }

  const filled = problem.fields.filter((f) => (answers[f.id] ?? "").trim() !== "").length;

  return (
    <div className="space-y-5">
      <div>
        <div className="flex items-center justify-between text-sm text-slate-600">
          <span className="font-semibold text-slate-900">{problem.title}</span>
          <span>
            {index + 1} / {problems.length}
          </span>
        </div>
        <div
          className="mt-2 h-2 overflow-hidden rounded-full bg-slate-200"
          role="progressbar"
          aria-label="세션 진행도"
          aria-valuemin={0}
          aria-valuemax={problems.length}
          aria-valuenow={index + (result ? 1 : 0)}
        >
          <div
            className="h-full rounded-full bg-indigo-600 transition-all"
            style={{ width: `${((index + (result ? 1 : 0)) / problems.length) * 100}%` }}
          />
        </div>
      </div>

      <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <Blocks blocks={problem.blocks} />
      </article>

      <form onSubmit={submit} className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        {problem.fields.map((field, i) => (
          <AnswerInput
            key={`${problem.id}-${field.id}`}
            number={i + 1}
            field={field}
            value={answers[field.id] ?? ""}
            onChange={(v) => setAnswers((a) => ({ ...a, [field.id]: v }))}
            result={result?.fields.find((r) => r.id === field.id)}
            locked={result !== null}
          />
        ))}

        {error && (
          <p role="alert" className="text-sm text-rose-700">
            {error}
          </p>
        )}

        {!result && (
          <div className="flex items-center justify-between gap-3 pt-1">
            <p className="text-sm text-slate-500">
              {filled === 0 ? "모르겠으면 비워 둔 채로 채점해서 풀이를 볼 수 있어요." : `${problem.fields.length}칸 중 ${filled}칸을 채웠어요.`}
            </p>
            <button
              type="submit"
              disabled={submitting}
              className="shrink-0 rounded-xl bg-indigo-600 px-5 py-2.5 font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
            >
              {submitting ? "채점 중…" : "채점하기"}
            </button>
          </div>
        )}
      </form>

      {result && (
        <section
          aria-live="polite"
          className={`rounded-2xl border p-5 shadow-sm ${result.correct ? "border-emerald-300 bg-emerald-50" : "border-amber-300 bg-amber-50"}`}
        >
          <h2 className={`text-lg font-bold ${result.correct ? "text-emerald-800" : "text-amber-900"}`}>
            {result.correct
              ? "모두 맞았어요!"
              : `${result.total_count}칸 중 ${result.correct_count}칸 맞았어요. 풀이를 확인해 보세요.`}
          </h2>
          <div className="mt-4 rounded-xl bg-white p-4">
            <h3 className="mb-3 text-sm font-semibold text-slate-600">풀이</h3>
            <Blocks blocks={result.solution} />
          </div>
          <div className="mt-4 flex items-center justify-end gap-4">
            {!result.correct && problem.concept_id && (
              <Link href={`/concept?id=${problem.concept_id}${problem.concept_part ? `&part=${problem.concept_part}` : ""}`} className="font-semibold text-indigo-700 hover:underline">
                개념 다시 보기
              </Link>
            )}
            <button
              type="button"
              onClick={next}
              autoFocus
              className="rounded-xl bg-indigo-600 px-5 py-2.5 font-semibold text-white hover:bg-indigo-700"
            >
              {isLast ? "결과 보기" : "다음 문제"}
            </button>
          </div>
        </section>
      )}
    </div>
  );
}

function AnswerInput({
  number,
  field,
  value,
  onChange,
  result,
  locked,
}: {
  number: number;
  field: Field;
  value: string;
  onChange: (value: string) => void;
  result?: GradeResult["fields"][number];
  locked: boolean;
}) {
  const inputId = `answer-${field.id}`;
  const mark = result ? (
    <span className={`shrink-0 text-sm font-bold ${result.correct ? "text-emerald-700" : "text-rose-700"}`}>
      {result.correct ? "✓ 정답" : "✗ 오답"}
    </span>
  ) : null;
  const tone = !result
    ? "border-slate-300 focus:border-indigo-500 focus:ring-indigo-200"
    : result.correct
      ? "border-emerald-400 bg-emerald-50"
      : "border-rose-400 bg-rose-50";

  return (
    <div>
      {field.kind === "choice" ? (
        <fieldset disabled={locked}>
          <legend className="flex w-full items-start justify-between gap-3 text-[15px] font-medium leading-6 text-slate-800">
            <span>
              {number}. {field.label}
            </span>
            {mark}
          </legend>
          <div className="mt-2 flex flex-wrap gap-2">
            {(field.options ?? []).map((option) => (
              <label
                key={option}
                className={`cursor-pointer rounded-lg border px-4 py-2 text-[15px] has-checked:border-indigo-600 has-checked:bg-indigo-50 has-checked:font-semibold ${locked ? "cursor-default border-slate-200" : "border-slate-300 hover:border-indigo-400"}`}
              >
                <input
                  type="radio"
                  name={inputId}
                  value={option}
                  checked={value === option}
                  onChange={() => onChange(option)}
                  className="mr-2 accent-indigo-600"
                />
                {option}
              </label>
            ))}
          </div>
        </fieldset>
      ) : (
        <>
          <label htmlFor={inputId} className="flex items-start justify-between gap-3 text-[15px] font-medium leading-6 text-slate-800">
            <span>
              {number}. {field.label}
            </span>
            {mark}
          </label>
          {field.kind === "output" ? (
            <textarea
              id={inputId}
              value={value}
              onChange={(e) => onChange(e.target.value)}
              readOnly={locked}
              rows={4}
              spellCheck={false}
              placeholder={field.hint}
              className={`mt-2 w-full rounded-lg border px-3 py-2 font-mono text-base outline-none placeholder:font-sans placeholder:text-slate-400 focus:ring-2 ${tone}`}
            />
          ) : (
          <input
            id={inputId}
            value={value}
            onChange={(e) => onChange(e.target.value)}
            readOnly={locked}
            inputMode={field.kind === "int" || field.kind === "bits" ? "numeric" : "text"}
            autoComplete="off"
            autoCapitalize="characters"
            spellCheck={false}
            placeholder={field.hint}
            className={`mt-2 w-full rounded-lg border px-3 py-2 font-mono text-base outline-none placeholder:font-sans placeholder:text-slate-400 focus:ring-2 ${tone}`}
          />
          )}
        </>
      )}
      {result && !result.correct && (
        <p className="mt-1.5 text-sm text-slate-700">
          정답: <span className={`font-mono font-semibold text-slate-900 ${field.kind === "output" ? "mt-1 block whitespace-pre" : ""}`}>{result.correct_answer}</span>
        </p>
      )}
    </div>
  );
}

function Summary({
  problems,
  history,
  picked,
  conceptUrl,
  onRestart,
}: {
  problems: Problem[];
  history: GradeResult[];
  picked: boolean;
  conceptUrl: string | null; // 개념 하나를 연습했으면 보던 곳으로 돌아가게 한다
  onRestart: () => void;
}) {
  const perfect = history.filter((r) => r.correct).length;
  const right = history.reduce((n, r) => n + r.correct_count, 0);
  const total = history.reduce((n, r) => n + r.total_count, 0);

  return (
    <div className="space-y-5">
      <section className="rounded-2xl bg-indigo-600 px-6 py-6 text-white shadow-sm">
        <h1 className="text-2xl font-bold">세션을 마쳤어요</h1>
        <p className="mt-2 text-indigo-100">
          {problems.length}문제 중 {perfect}문제를 모두 맞혔고, 답안 {total}칸 중 {right}칸이 정답이에요.
        </p>
      </section>

      <ol className="space-y-2">
        {problems.map((p, i) => {
          const r = history[i];
          return (
            <li key={p.id} className="flex items-center justify-between rounded-xl border border-slate-200 bg-white px-4 py-3">
              <span className="font-medium text-slate-900">
                {i + 1}. {p.title}
              </span>
              <span className={`text-sm font-semibold ${r?.correct ? "text-emerald-700" : "text-amber-700"}`}>
                {r ? `${r.correct_count} / ${r.total_count}칸` : "-"}
              </span>
            </li>
          );
        })}
      </ol>

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={onRestart}
          className="rounded-xl bg-indigo-600 px-5 py-2.5 font-semibold text-white hover:bg-indigo-700"
        >
          {picked ? "같은 문제 다시 풀기" : "새 문제로 다시 하기"}
        </button>
        {conceptUrl && (
          <Link href={conceptUrl} className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 font-semibold text-slate-800 hover:bg-slate-50">
            개념으로 돌아가기
          </Link>
        )}
        {(picked || perfect < problems.length) && (
          <Link href="/review" className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 font-semibold text-slate-800 hover:bg-slate-50">
            틀린 문제 보기
          </Link>
        )}
        <Link href="/" className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 font-semibold text-slate-800 hover:bg-slate-50">
          처음으로
        </Link>
      </div>
    </div>
  );
}
