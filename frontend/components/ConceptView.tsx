"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { getConcept, type Concept, type ConceptPart } from "@/lib/api";
import TraceView from "./TraceView";

export default function ConceptView() {
  const params = useSearchParams();
  const id = params.get("id") ?? "";
  const part = params.get("part") ?? "";
  return <Loaded key={`${id}:${part}`} id={id} part={part} />;
}

/** 개념 묶음 하나. 부분마다 1분 요약 → 한 줄씩 따라가기 → 그 개념의 문제만 풀기. */
function Loaded({ id, part }: { id: string; part: string }) {
  const [concept, setConcept] = useState<Concept | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;
    getConcept(id)
      .then((c) => !ignore && setConcept(c))
      .catch((e: Error) => !ignore && setError(e.message));
    return () => {
      ignore = true;
    };
  }, [id]);

  if (!concept)
    return error ? (
      <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-rose-800">{error}</p>
    ) : (
      <p className="py-10 text-center text-slate-500">개념을 불러오는 중이에요…</p>
    );

  return (
    <div className="space-y-5">
      <section className="rounded-2xl bg-indigo-600 px-6 py-6 text-white shadow-sm">
        <h1 className="text-2xl font-bold">{concept.title}</h1>
        <p className="mt-2 leading-7">요약을 읽고, 안 보고 떠올려 본 뒤, 바로 문제를 풀어요.</p>
        <details className="mt-3 text-sm">
          <summary className="cursor-pointer font-semibold text-indigo-100">기출에서는 어떻게 나왔나</summary>
          <p className="mt-2 leading-6">{concept.why}</p>
        </details>
      </section>

      {concept.parts.map((p) => (
        <Part key={p.id} part={p} drill={concept.drill} target={p.id === part} />
      ))}

      <section className="rounded-2xl border border-indigo-200 bg-indigo-50 p-5">
        <h2 className="text-lg font-bold text-slate-900">모두 섞어서 확인해요</h2>
        <div className="mt-4 flex flex-wrap gap-3">
          {concept.practice.map((p) => (
            <Link
              key={p.generator}
              href={`/session?generator=${p.generator}`}
              className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 font-semibold text-slate-800 hover:bg-slate-50"
            >
              {p.label}
            </Link>
          ))}
        </div>
      </section>

      <p className="text-sm text-slate-600">쪽수는 『{concept.book}』 기준이에요. 설명은 책을 옮긴 것이 아니라 새로 썼어요.</p>
    </div>
  );
}

function Part({ part, drill, target }: { part: ConceptPart; drill: string; target: boolean }) {
  const ref = useRef<HTMLElement>(null);
  useEffect(() => {
    if (target) ref.current?.scrollIntoView();
  }, [target]);

  return (
    <section ref={ref} className="scroll-mt-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-xl font-bold text-slate-900">{part.title}</h2>
        <span className="text-sm text-slate-600">책 {part.book}</span>
      </div>
      <pre className="mt-3 overflow-x-auto rounded-xl bg-slate-900 px-4 py-3 font-mono text-sm leading-6 text-slate-100">{part.syntax}</pre>
      <p className="mt-3 text-[17px] font-semibold leading-7 text-slate-900">{part.read}</p>
      <ul className="mt-2 list-disc space-y-1 pl-5 text-[15px] leading-6 text-slate-700 marker:text-slate-400">
        {part.watch.map((w) => (
          <li key={w}>{w}</li>
        ))}
      </ul>
      <details className="mt-4" open={target}>
        <summary className="cursor-pointer font-semibold text-indigo-700">예시 코드 한 줄씩 따라가기</summary>
        <div className="mt-3">
          <TraceView code={part.code} steps={part.steps} />
        </div>
      </details>
      <Link
        href={`/session?generator=${drill}&topic=${part.id}`}
        className="mt-4 inline-block rounded-xl bg-indigo-600 px-5 py-2.5 font-semibold text-white hover:bg-indigo-700"
      >
        {part.title} 문제 3개 풀기
      </Link>
    </section>
  );
}
