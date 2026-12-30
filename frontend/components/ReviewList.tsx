"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { getReview, type ReviewItem } from "@/lib/api";
import Blocks from "./Blocks";

const MAX_PICK = 10; // 백엔드가 한 세션에 받는 최대 문제 수
const RANDOM_COUNT = 5;

const refOf = (item: ReviewItem) => `${item.generator}:${item.seed}`;
const sessionUrl = (refs: string[]) => `/session?problems=${refs.join(",")}`;

/** 링크로 들어올 때마다 새로 시작한다(SessionRunner 와 같은 까닭). */
export default function ReviewList() {
  const { bfcacheId } = useRouter();
  return <List key={bfcacheId} />;
}

/** 틀렸던 문제 목록. 미리 보고 골라서 풀거나 무작위로 푼다. */
function List() {
  const router = useRouter();
  const [items, setItems] = useState<ReviewItem[] | null>(null);
  const [error, setError] = useState("");
  const [picked, setPicked] = useState<string[]>([]);

  useEffect(() => {
    let ignore = false;
    getReview()
      .then((r) => !ignore && setItems(r.items))
      .catch((e: Error) => !ignore && setError(e.message));
    return () => {
      ignore = true;
    };
  }, []);

  if (!items)
    return error ? (
      <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-rose-800">{error}</p>
    ) : (
      <p className="py-10 text-center text-slate-500">틀린 문제를 불러오는 중이에요…</p>
    );

  const wrong = items.filter((i) => !i.solved);
  const solved = items.filter((i) => i.solved);
  const randomCount = Math.min(RANDOM_COUNT, wrong.length);

  function startRandom() {
    const refs = wrong.map(refOf);
    for (let i = refs.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [refs[i], refs[j]] = [refs[j], refs[i]];
    }
    router.push(sessionUrl(refs.slice(0, RANDOM_COUNT)));
  }

  function toggle(ref: string) {
    setPicked((p) => (p.includes(ref) ? p.filter((r) => r !== ref) : [...p, ref]));
  }

  const card = (item: ReviewItem) => {
    const ref = refOf(item);
    const checked = picked.includes(ref);
    return (
      <li key={ref} className={`rounded-xl border bg-white ${checked ? "border-indigo-500" : "border-slate-200"}`}>
        <label className="flex cursor-pointer items-center gap-3 px-4 py-3">
          <input
            type="checkbox"
            checked={checked}
            disabled={!checked && picked.length >= MAX_PICK}
            onChange={() => toggle(ref)}
            className="size-5 shrink-0 accent-indigo-600"
          />
          <span className="min-w-0">
            <span className="block font-medium text-slate-900">{item.problem.title}</span>
            <span className="block text-sm text-slate-600">
              {when(item.last_at)}에 {item.solved ? "맞힘" : "틀림"} · 지금까지 {item.wrong_count}번 틀림
            </span>
          </span>
        </label>
        <details className="border-t border-slate-100 px-4 py-2">
          <summary className="cursor-pointer text-sm font-semibold text-indigo-700">문제 미리 보기</summary>
          <div className="py-3">
            <Blocks blocks={item.problem.blocks} />
          </div>
        </details>
      </li>
    );
  };

  return (
    <div className="space-y-6">
      <section>
        <h1 className="text-2xl font-bold text-slate-900">틀린 문제 복습</h1>
        <p className="mt-1 text-slate-600">
          {items.length === 0
            ? "아직 틀린 문제가 없어요. 틀린 문제가 생기면 여기에 모여요."
            : `풀 문제를 고르거나 무작위로 풀어 보세요. 한 번에 ${MAX_PICK}문제까지 고를 수 있어요.`}
        </p>
      </section>

      {items.length > 0 && (
        <div className="sticky top-0 z-10 flex flex-wrap items-center gap-3 border-b border-slate-200 bg-slate-50 py-3">
          <button
            type="button"
            disabled={picked.length === 0}
            onClick={() => router.push(sessionUrl(picked))}
            className="rounded-xl bg-indigo-600 px-5 py-2.5 font-semibold text-white hover:bg-indigo-700 disabled:opacity-40"
          >
            고른 {picked.length}문제 풀기
          </button>
          {wrong.length > 0 && (
            <button
              type="button"
              onClick={startRandom}
              className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 font-semibold text-slate-800 hover:bg-slate-50"
            >
              무작위 {randomCount}문제 풀기
            </button>
          )}
        </div>
      )}

      {wrong.length > 0 && (
        <section>
          <h2 className="text-lg font-bold text-slate-900">아직 못 맞힌 문제 ({wrong.length})</h2>
          <ul className="mt-3 space-y-3">{wrong.map(card)}</ul>
        </section>
      )}
      {solved.length > 0 && (
        <section>
          <h2 className="text-lg font-bold text-slate-900">틀렸다가 맞힌 문제 ({solved.length})</h2>
          <ul className="mt-3 space-y-3">{solved.map(card)}</ul>
        </section>
      )}

      <Link href="/" className="inline-block font-semibold text-indigo-700 hover:underline">처음으로</Link>
    </div>
  );
}

function when(iso: string) {
  const d = new Date(iso);
  return `${d.getMonth() + 1}월 ${d.getDate()}일 ${d.getHours()}:${String(d.getMinutes()).padStart(2, "0")}`;
}
