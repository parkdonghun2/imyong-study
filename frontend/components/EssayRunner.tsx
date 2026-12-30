"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";
import {
  getEssay,
  getEssayKey,
  gradeEssay,
  type AiStatus,
  type Essay,
  type EssayKey,
  type EssayLevel,
  type EssayResult,
} from "@/lib/api";

const MAX_CHARS = 2000; // 백엔드 ai_grader.MAX_ANSWER_CHARS 와 같다

const LEVELS: Record<EssayLevel, { label: string; tone: string }> = {
  full: { label: "✓ 충족", tone: "text-emerald-700" },
  partial: { label: "△ 부분 충족", tone: "text-amber-700" },
  none: { label: "✗ 미충족", tone: "text-rose-700" },
};

/** 링크로 들어올 때마다 새로 시작한다(SessionRunner 와 같은 까닭). */
export default function EssayRunner() {
  const { bfcacheId } = useRouter();
  const id = useSearchParams().get("id") ?? "";
  return <EssayForm key={`${bfcacheId}:${id}`} id={id} />;
}

function EssayForm({ id }: { id: string }) {
  const [essay, setEssay] = useState<Essay | null>(null);
  const [ai, setAi] = useState<AiStatus | null>(null);
  const [answer, setAnswer] = useState("");
  const [result, setResult] = useState<EssayResult | null>(null);
  const [answerKey, setAnswerKey] = useState<EssayKey | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;
    getEssay(id)
      .then((data) => {
        if (ignore) return;
        setEssay(data.essay);
        setAi(data.ai);
      })
      .catch((e: Error) => !ignore && setError(e.message));
    return () => {
      ignore = true;
    };
  }, [id]);

  async function run(action: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      await action();
    } catch (e) {
      setError(e instanceof Error ? e.message : "요청에 실패했어요.");
    } finally {
      setBusy(false);
    }
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    void run(async () => setResult(await gradeEssay(id, answer)));
  }

  function retry() {
    setResult(null);
    setAnswerKey(null);
    setError("");
  }

  const alert = error && (
    <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
      {error}
    </p>
  );

  if (!essay)
    return error ? (
      <div className="space-y-4">
        {alert}
        <Link href="/" className="font-semibold text-indigo-700 hover:underline">
          처음으로 돌아가기
        </Link>
      </div>
    ) : (
      <p className="py-10 text-center text-slate-500">문항을 불러오는 중이에요…</p>
    );

  const done = result !== null || answerKey !== null;

  return (
    <div className="space-y-5">
      <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h1 className="flex items-center justify-between gap-3 text-sm font-semibold text-slate-900">
          {essay.title}
          <span className="shrink-0 font-normal text-slate-600">{essay.total}점</span>
        </h1>
        <p className="mt-3 leading-7 text-slate-800">{essay.question}</p>
      </article>

      <form onSubmit={submit} className="space-y-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <label htmlFor="essay-answer" className="block font-medium text-slate-800">
          내 답안
        </label>
        <textarea
          id="essay-answer"
          value={answer}
          onChange={(e) => setAnswer(e.target.value)}
          readOnly={done || busy}
          maxLength={MAX_CHARS}
          rows={8}
          placeholder="실제 시험처럼 문장으로 써 보세요."
          className="w-full rounded-lg border border-slate-300 px-3 py-2 leading-7 outline-none placeholder:text-slate-400 read-only:bg-slate-50 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
        />
        <p className="text-right text-sm text-slate-500">
          {answer.length} / {MAX_CHARS}자
        </p>
        {alert}
        {!done && (
          <>
            {ai && !ai.ready && (
              <p className="rounded-lg bg-amber-50 px-4 py-3 text-sm text-amber-900">
                {ai.reason} 모범답안을 보고 스스로 채점할 수는 있어요.
              </p>
            )}
            <div className="flex flex-wrap items-center justify-end gap-3">
              <button
                type="button"
                disabled={busy}
                onClick={() => run(async () => setAnswerKey(await getEssayKey(id)))}
                className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 font-semibold text-slate-800 hover:bg-slate-50 disabled:opacity-60"
              >
                모범답안 보기
              </button>
              <button
                type="submit"
                disabled={busy || !ai?.ready || answer.trim() === ""}
                className="rounded-xl bg-indigo-600 px-5 py-2.5 font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
              >
                {busy ? "기다려 주세요…" : "AI로 채점하기"}
              </button>
            </div>
          </>
        )}
      </form>

      {result && (
        <section aria-live="polite" className="space-y-4 rounded-2xl border border-indigo-200 bg-indigo-50 p-5 shadow-sm">
          <h2 className="text-lg font-bold text-indigo-900">
            {result.total}점 중 {result.score}점
          </h2>
          <p className="leading-7 text-slate-800">{result.feedback}</p>
          <ul className="space-y-2">
            {result.criteria.map((c) => (
              <li key={c.id} className="rounded-xl bg-white p-4">
                <p className={`flex justify-between gap-3 text-sm font-bold ${LEVELS[c.level].tone}`}>
                  {LEVELS[c.level].label}
                  <span className="shrink-0">
                    {c.earned} / {c.points}점
                  </span>
                </p>
                <p className="mt-1 text-[15px] leading-6 text-slate-800">{c.comment}</p>
                <p className="mt-2 text-sm leading-5 text-slate-500">채점 기준: {c.text}</p>
              </li>
            ))}
          </ul>
          <ModelAnswer text={result.model_answer} source={result.source} />
          <p className="text-sm text-slate-600">AI 채점은 틀릴 수 있어요. 모범답안과 비교해 참고로만 보세요.</p>
        </section>
      )}

      {answerKey && (
        <section aria-live="polite" className="space-y-4 rounded-2xl border border-slate-200 bg-slate-50 p-5 shadow-sm">
          <h2 className="text-lg font-bold text-slate-900">스스로 채점해 보세요</h2>
          <ul className="list-disc space-y-1.5 pl-5 text-[15px] leading-6 text-slate-800">
            {answerKey.criteria.map((c) => (
              <li key={c.id}>
                ({c.points}점) {c.text}
              </li>
            ))}
          </ul>
          <ModelAnswer text={answerKey.model_answer} source={answerKey.source} />
        </section>
      )}

      {done && (
        <div className="flex gap-3">
          <button
            type="button"
            onClick={retry}
            className="rounded-xl bg-indigo-600 px-5 py-2.5 font-semibold text-white hover:bg-indigo-700"
          >
            답안 고쳐 쓰기
          </button>
          <Link href="/" className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 font-semibold text-slate-800 hover:bg-slate-50">
            처음으로
          </Link>
        </div>
      )}
    </div>
  );
}

function ModelAnswer({ text, source }: { text: string; source: string }) {
  return (
    <div className="rounded-xl bg-white p-4">
      <h3 className="text-sm font-semibold text-slate-600">모범답안</h3>
      <p className="mt-2 leading-7 text-slate-800">{text}</p>
      <p className="mt-2 text-sm text-slate-500">근거: {source}</p>
    </div>
  );
}
