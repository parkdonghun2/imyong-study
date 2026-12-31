"use client";

import { useState } from "react";
import type { TraceStep } from "@/lib/api";

/** C 코드를 한 줄씩 실행해 보는 화면. 실행 과정은 백엔드(c_tracer)가 미리 만들어 보낸다. */
export default function TraceView({ code, steps }: { code: string; steps: TraceStep[] }) {
  const [at, setAt] = useState(0);
  const step = steps[at];
  const before = new Map(steps[at - 1]?.vars.map((v) => [v.name, v.value]));
  const button = "rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm font-semibold text-slate-800 hover:bg-slate-50 disabled:opacity-40";

  return (
    <div className="overflow-hidden rounded-xl border border-slate-200">
      <pre className="overflow-x-auto bg-slate-900 py-3 font-mono text-sm leading-6 text-slate-100">
        {code.split("\n").map((line, i) => {
          const now = i + 1 === step.line;
          return (
            <div key={i} aria-current={now ? "step" : undefined} className={`min-w-max px-3 ${now ? "bg-amber-300 font-semibold text-slate-900" : ""}`}>
              <span aria-hidden className="mr-2 inline-block w-4 select-none">{now ? "▶" : ""}</span>
              {line || " "}
            </div>
          );
        })}
      </pre>

      <div className="space-y-3 bg-slate-50 p-4">
        <p aria-live="polite" className="min-h-6 font-mono text-[15px] font-semibold text-slate-900">{step.note}</p>

        <div className="flex min-h-9 flex-wrap items-center gap-2 text-sm">
          <span className="text-slate-600">변수</span>
          {step.vars.map((v) => {
            const changed = before.get(v.name) !== v.value;
            return (
              <span
                key={v.name}
                className={`rounded-md border px-2.5 py-1 font-mono ${changed ? "border-amber-400 bg-amber-100 font-bold text-slate-900" : "border-slate-200 bg-white text-slate-800"}`}
              >
                {v.name} {v.value.startsWith("→") ? "" : "= "}{v.value}
              </span>
            );
          })}
        </div>

        <div className="text-sm">
          <span className="text-slate-600">지금까지의 출력</span>
          <pre className="mt-1 min-h-9 overflow-x-auto rounded-md border border-slate-200 bg-white px-3 py-1.5 font-mono text-slate-900">{step.out}</pre>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button type="button" className={button} disabled={at === 0} onClick={() => setAt(0)}>처음</button>
          <button type="button" className={button} disabled={at === 0} onClick={() => setAt(at - 1)}>이전</button>
          <button
            type="button"
            disabled={at === steps.length - 1}
            onClick={() => setAt(at + 1)}
            className="rounded-lg bg-indigo-600 px-4 py-1.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-40"
          >
            다음 줄
          </button>
          <button type="button" className={button} disabled={at === steps.length - 1} onClick={() => setAt(steps.length - 1)}>끝</button>
          <span className="ml-auto text-sm text-slate-600">{at + 1} / {steps.length}</span>
        </div>
      </div>
    </div>
  );
}
