"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { getConcept, type Concept } from "@/lib/api";
import Blocks from "./Blocks";

export default function ConceptView() {
  const id = useSearchParams().get("id") ?? "";
  return <Loaded key={id} id={id} />;
}

/** 개념 하나: 왜 배우나 → 짧은 설명과 한 줄씩 따라가기 → 문제로 확인. */
function Loaded({ id }: { id: string }) {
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
        <p className="mt-3 text-sm font-semibold text-indigo-100">기출에서는</p>
        <p className="mt-1 leading-7">{concept.why}</p>
      </section>

      {concept.parts.map((part) => (
        <section key={part.title} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="mb-3 text-lg font-bold text-slate-900">{part.title}</h2>
          <Blocks blocks={part.blocks} />
        </section>
      ))}

      <section className="rounded-2xl border border-indigo-200 bg-indigo-50 p-5">
        <h2 className="text-lg font-bold text-slate-900">이제 문제로 확인해요</h2>
        <p className="mt-1 text-sm text-slate-700">틀리면 풀이에서 한 줄씩 다시 따라갈 수 있어요.</p>
        <div className="mt-4 flex flex-wrap gap-3">
          {concept.practice.map((p, i) => (
            <Link
              key={p.generator}
              href={`/session?generator=${p.generator}`}
              className={`rounded-xl px-5 py-2.5 font-semibold ${i === 0 ? "bg-indigo-600 text-white hover:bg-indigo-700" : "border border-slate-300 bg-white text-slate-800 hover:bg-slate-50"}`}
            >
              {p.label}
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
