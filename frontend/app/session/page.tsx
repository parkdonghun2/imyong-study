import { Suspense } from "react";
import SessionRunner from "@/components/SessionRunner";

export default function SessionPage() {
  return (
    <Suspense fallback={<p className="py-10 text-center text-slate-500">문제를 준비하는 중이에요…</p>}>
      <SessionRunner />
    </Suspense>
  );
}
