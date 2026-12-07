import { linkClassName, nodeClassName } from "../../presentation/canvasClasses";
import type { LegendItem } from "../../types/graphView";

interface GraphLegendProps {
  items: LegendItem[];
}

/**
 * Legend with the meaning of node colors, edge styles and circles.
 *
 * @param props.items Entries produced by the scene adapter. They are drawn
 *        with the same CSS classes as the canvas (`canvasClasses`), so the
 *        legend always matches what is drawn.
 */
export function GraphLegend({ items }: GraphLegendProps) {
  return (
    <ul className="mt-3 flex flex-wrap gap-x-4 gap-y-2 text-xs text-slate-400">
      {items.map((item) => (
        <li key={`${item.kind}-${item.label}`} className="flex items-center gap-2">
          <svg width="22" height="14" aria-hidden="true">
            {item.kind === "node" && (
              <g className={nodeClassName(item.tone, { suggested: item.suggested })}>
                <circle cx="11" cy="7" r="5.5" />
              </g>
            )}
            {item.kind === "link" && (
              <line
                className={linkClassName(item.tone, item.emphasis, item.available ?? true)}
                x1="1"
                y1="7"
                x2="21"
                y2="7"
              />
            )}
            {item.kind === "circle" && (
              <circle className="surveillance-circle" cx="11" cy="7" r="6" />
            )}
          </svg>
          {item.label}
        </li>
      ))}
    </ul>
  );
}
