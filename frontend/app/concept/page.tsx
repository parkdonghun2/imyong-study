import { Suspense } from "react";
import ConceptView from "@/components/ConceptView";

export default function ConceptPage() {
  return (
    <Suspense fallback={<p className="py-10 text-center text-slate-500">개념을 불러오는 중이에요…</p>}>
      <ConceptView />
    </Suspense>
  );
}
