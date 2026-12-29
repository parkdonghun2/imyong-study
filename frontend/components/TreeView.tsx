import type { TreeNode } from "@/lib/api";

type Placed = { label: string; x: number; y: number; width: number };
type Edge = { from: Placed; to: Placed; label: string };

const NODE_HEIGHT = 36;
const LEVEL_GAP = 62;
const GAP = 8;

// 한글은 넓고 영문·숫자는 좁다.
function labelWidth(label: string) {
  let w = 0;
  for (const ch of label) w += ch.charCodeAt(0) > 0x2e7f ? 15 : 9;
  return Math.max(NODE_HEIGHT, w + 18);
}

/** 이진 트리를 그린다. 중위 순서로 가로 위치를, 깊이로 세로 위치를 정한다. */
export default function TreeView({ root, edgeLabels = false }: { root: TreeNode; edgeLabels?: boolean }) {
  const nodes: Placed[] = [];
  const edges: Edge[] = [];
  let cursor = 0; // 다음 노드를 놓을 가로 위치. 노드마다 자기 너비만큼만 차지한다.

  function place(node: TreeNode, depth: number): Placed {
    const left = node.left ? place(node.left, depth + 1) : null;
    const w = labelWidth(node.label);
    const me: Placed = {
      label: node.label,
      x: cursor + GAP / 2 + w / 2,
      y: depth * LEVEL_GAP + NODE_HEIGHT / 2 + 4,
      width: w,
    };
    cursor += w + GAP;
    nodes.push(me);
    const right = node.right ? place(node.right, depth + 1) : null;
    if (left) edges.push({ from: me, to: left, label: "0" });
    if (right) edges.push({ from: me, to: right, label: "1" });
    return me;
  }
  place(root, 0);

  const width = cursor;
  const height = Math.max(...nodes.map((n) => n.y)) + NODE_HEIGHT / 2 + 4;

  return (
    <div>
      <svg
        viewBox={`0 0 ${width} ${height}`}
        style={{ width: "100%", maxWidth: width }}
        className="mx-auto h-auto"
        role="img"
        aria-label="이진 트리 그림"
      >
        {edges.map((e, i) => (
          <g key={i}>
            <line x1={e.from.x} y1={e.from.y} x2={e.to.x} y2={e.to.y} className="stroke-slate-400" strokeWidth={1.5} />
            {edgeLabels && (
              <text
                x={(e.from.x + e.to.x) / 2 + (e.to.x < e.from.x ? -9 : 9)}
                y={(e.from.y + e.to.y) / 2 - 2}
                textAnchor="middle"
                className="fill-indigo-700 font-mono text-[13px] font-semibold"
              >
                {e.label}
              </text>
            )}
          </g>
        ))}
        {nodes.map((n, i) => (
          <g key={i}>
            <rect
              x={n.x - n.width / 2}
              y={n.y - NODE_HEIGHT / 2}
              width={n.width}
              height={NODE_HEIGHT}
              rx={NODE_HEIGHT / 2}
              className="fill-white stroke-slate-500"
              strokeWidth={1.5}
            />
            <text x={n.x} y={n.y} textAnchor="middle" dominantBaseline="central" className="fill-slate-900 text-[15px] font-medium">
              {n.label}
            </text>
          </g>
        ))}
      </svg>
    </div>
  );
}
