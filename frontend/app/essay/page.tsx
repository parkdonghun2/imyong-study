import { Suspense } from "react";
import EssayRunner from "@/components/EssayRunner";

export default function EssayPage() {
  return (
    <Suspense fallback={<p className="py-10 text-center text-slate-500">문항을 불러오는 중이에요…</p>}>
      <EssayRunner />
    </Suspense>
  );
}
