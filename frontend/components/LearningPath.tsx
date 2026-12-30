"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { getConcepts, getCurriculum, getStats, type ConceptInfo, type Curriculum, type Stats, type Subject } from "@/lib/api";

type State =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "ready"; data: Curriculum; concepts: ConceptInfo[] };

export default function LearningPath() {
  const [state, setState] = useState<State>({ status: "loading" });
  const [stats, setStats] = useState<Stats | null>(null);

  useEffect(() => {
    let ignore = false;
    Promise.all([getCurriculum(), getConcepts()])
      .then(([data, { concepts }]) => !ignore && setState({ status: "ready", data, concepts }))
      .catch((e: Error) => !ignore && setState({ status: "error", message: e.message }));
    // 기록을 못 읽어도 연습은 할 수 있으므로 오류를 띄우지 않고 기록 부분만 숨긴다.
    getStats()
      .then((s) => !ignore && setStats(s))
      .catch(() => !ignore && setStats(null));
    return () => {
      ignore = true;
    };
  }, []);

  if (state.status === "loading") return <p className="py-10 text-center text-slate-500">단원 지도를 불러오는 중이에요…</p>;
  if (state.status === "error")
    return (
      <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-rose-800">
        {state.message}
      </p>
    );

  const { concepts } = state;
  const { subjects, generators } = state.data;
  const areaCount = subjects.reduce((n, s) => n + s.areas.length, 0);
  const essays = subjects.flatMap((s) => s.areas.flatMap((a) => a.essays.map((e) => ({ ...e, subject: s.name }))));
  const categories = [...new Set(subjects.map((s) => s.category))];

  return (
    <div className="space-y-8">
      <section className="rounded-2xl bg-indigo-600 px-6 py-6 text-white shadow-sm">
        <h1 className="text-2xl font-bold">오늘의 연습</h1>
        <p className="mt-2 text-indigo-100">여러 유형을 섞은 5문제예요. 풀자마자 채점과 풀이를 볼 수 있어요.</p>
        {stats && (
          <p className="mt-3 text-sm font-medium">
            {stats.streak_days > 0 ? `${stats.streak_days}일 연속 학습 중` : "오늘부터 연속 학습을 시작해 보세요"} · 오늘{" "}
            {stats.today_count}문제 풀었어요
          </p>
        )}
        <div className="mt-4 flex flex-wrap gap-3">
          <Link
            href="/session"
            className="rounded-xl bg-white px-5 py-2.5 font-semibold text-indigo-700 shadow-sm hover:bg-indigo-50"
          >
            섞어서 5문제 풀기
          </Link>
          {stats && stats.review_count > 0 && (
            <Link
              href="/session?review=1"
              className="rounded-xl border border-indigo-300 px-5 py-2.5 font-semibold text-white hover:bg-indigo-700"
            >
              틀린 문제 복습 ({stats.review_count})
            </Link>
          )}
        </div>
      </section>

      <section>
        <h2 className="text-lg font-bold text-slate-900">개념부터 배우기</h2>
        <p className="mt-1 text-sm text-slate-600">개념이 가물가물하면 여기서 시작해요. 짧게 배우고 바로 문제로 확인해요.</p>
        <ul className="mt-3 space-y-3">
          {concepts.map((c) => (
            <li key={c.id}>
              <Link
                href={`/concept?id=${c.id}`}
                className="flex items-center justify-between gap-3 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-3 font-medium text-slate-900 hover:border-indigo-400"
              >
                <span>
                  {c.title}
                  <span className="block text-sm font-normal text-slate-600">{c.summary}</span>
                </span>
                <span aria-hidden className="text-indigo-600">→</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2 className="text-lg font-bold text-slate-900">유형별 연습</h2>
        <p className="mt-1 text-sm text-slate-600">한 유형만 5문제 연달아 풀어요. 수치는 매번 바뀌어요.</p>
        <ul className="mt-3 grid gap-3 sm:grid-cols-2">
          {generators.map((g) => (
            <li key={g.key}>
              <Link
                href={`/session?generator=${g.key}`}
                className="flex items-center justify-between rounded-xl border border-slate-200 bg-white px-4 py-3 font-medium text-slate-900 hover:border-indigo-400 hover:bg-indigo-50"
              >
                {g.title}
                <span aria-hidden className="text-indigo-600">→</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2 className="text-lg font-bold text-slate-900">서술형 연습</h2>
        <p className="mt-1 text-sm text-slate-600">글로 답을 쓰면 AI가 채점 기준에 따라 채점하고 설명해 줘요.</p>
        <ul className="mt-3 grid gap-3 sm:grid-cols-2">
          {essays.map((e) => (
            <li key={e.id}>
              <Link
                href={`/essay?id=${e.id}`}
                className="flex items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3 font-medium text-slate-900 hover:border-indigo-400 hover:bg-indigo-50"
              >
                <span>
                  {e.title}
                  <span className="block text-sm font-normal text-slate-500">{e.subject}</span>
                </span>
                <span aria-hidden className="text-indigo-600">→</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2 className="text-lg font-bold text-slate-900">단원 지도</h2>
        <p className="mt-1 text-sm text-slate-600">
          평가원이 공개한 평가 영역 {subjects.length}개 과목, {areaCount}개 영역이에요. 문제가 준비된 영역부터 연습할 수 있어요.
        </p>
        {categories.map((category) => (
          <div key={category} className="mt-4">
            <h3 className="text-sm font-semibold text-slate-500">{category}</h3>
            <ul className="mt-2 space-y-2">
              {subjects
                .filter((s) => s.category === category)
                .map((s) => (
                  <SubjectCard key={s.id} subject={s} />
                ))}
            </ul>
          </div>
        ))}
      </section>
    </div>
  );
}

function SubjectCard({ subject }: { subject: Subject }) {
  const ready = subject.generator_count + subject.essay_count > 0;
  const counts = [
    subject.generator_count > 0 && `유형 ${subject.generator_count}개`,
    subject.essay_count > 0 && `서술형 ${subject.essay_count}개`,
  ].filter(Boolean);
  return (
    <li>
      <details className="group rounded-xl border border-slate-200 bg-white" open={ready}>
        <summary className="flex cursor-pointer list-none items-center justify-between gap-3 px-4 py-3">
          <span className="font-semibold text-slate-900">{subject.name}</span>
          <span className="flex items-center gap-2 text-sm">
            {ready ? (
              <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 font-medium text-emerald-700">
                {counts.join(" · ")}
              </span>
            ) : (
              <span className="text-slate-400">준비 중</span>
            )}
            <span aria-hidden className="text-slate-400 transition-transform group-open:rotate-90">›</span>
          </span>
        </summary>
        <ul className="divide-y divide-slate-100 border-t border-slate-100">
          {subject.areas.map((area) => (
            <li key={area.id} className="flex items-start justify-between gap-3 px-4 py-2.5">
              <div className="min-w-0">
                <p className="text-[15px] font-medium text-slate-800">{area.name}</p>
                <p className="mt-0.5 text-sm leading-5 text-slate-500">{area.elements.join(" · ")}</p>
                {area.essays.map((e) => (
                  <Link
                    key={e.id}
                    href={`/essay?id=${e.id}`}
                    className="mt-1 block text-sm font-semibold text-indigo-700 hover:underline"
                  >
                    서술형: {e.title}
                  </Link>
                ))}
              </div>
              {area.generators.length > 0 && (
                <Link
                  href={`/session?area_id=${area.id}`}
                  className="shrink-0 rounded-lg bg-indigo-600 px-3 py-1.5 text-sm font-semibold text-white hover:bg-indigo-700"
                >
                  연습
                </Link>
              )}
            </li>
          ))}
        </ul>
      </details>
    </li>
  );
}
