import { Suspense } from "react";
import ReviewList from "@/components/ReviewList";

export default function ReviewPage() {
  return (
    <Suspense fallback={<p className="py-10 text-center text-slate-500">틀린 문제를 불러오는 중이에요…</p>}>
      <ReviewList />
    </Suspense>
  );
}
