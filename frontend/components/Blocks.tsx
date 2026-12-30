import type { Block } from "@/lib/api";
import TraceView from "./TraceView";
import TreeView from "./TreeView";

/** 문제 본문과 풀이를 이루는 조각(글, 목록, 표, 트리)을 그린다. */
export default function Blocks({ blocks }: { blocks: Block[] }) {
  return (
    <div className="space-y-4">
      {blocks.map((block, i) => (
        <BlockView key={i} block={block} />
      ))}
    </div>
  );
}

function BlockView({ block }: { block: Block }) {
  switch (block.type) {
    case "text":
      return <p className="leading-7 text-slate-800">{block.text}</p>;
    case "list":
      return (
        <section className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
          {block.title && <h3 className="mb-2 text-sm font-semibold text-slate-600">{block.title}</h3>}
          <ul className="list-disc space-y-1.5 pl-5 text-[15px] leading-6 text-slate-800 marker:text-slate-400">
            {block.items.map((item, i) => (
              <li key={i} className="break-words">{item}</li>
            ))}
          </ul>
        </section>
      );
    case "table":
      return (
        <figure>
          <div className="overflow-x-auto">
            <table className="mx-auto border-collapse text-center text-[15px]">
              <thead>
                <tr>
                  {block.headers.map((h, i) => (
                    <th key={i} className="border border-slate-300 bg-slate-100 px-3 py-1.5 font-semibold text-slate-700">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {block.rows.map((row, r) => (
                  <tr key={r}>
                    {row.map((cell, c) => (
                      <td key={c} className="border border-slate-300 px-3 py-1.5 font-mono text-slate-900">
                        {cell}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {block.caption && <figcaption className="mt-2 text-center text-sm text-slate-500">{block.caption}</figcaption>}
        </figure>
      );
    case "code":
      return <pre className="overflow-x-auto rounded-xl bg-slate-900 px-4 py-3 font-mono text-sm leading-6 text-slate-100">{block.code}</pre>;
    case "trace":
      return <TraceView code={block.code} steps={block.steps} />;
    case "tree":
      return (
        <figure>
          <TreeView root={block.root} edgeLabels={block.edgeLabels} />
          {block.caption && <figcaption className="mt-2 text-center text-sm text-slate-500">{block.caption}</figcaption>}
        </figure>
      );
  }
}
