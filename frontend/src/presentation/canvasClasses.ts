import type { LinkEmphasis, LinkTone, NodeTone } from "../types/graphView";

/**
 * CSS classes of an edge. Shared by the canvas and the legend so both
 * always draw the same style.
 *
 * @param tone Edge category (path, bridge, corridor).
 * @param emphasis Visual state (highlight, covered, focus...).
 * @param available False draws the edge as unavailable (red dashes).
 * @returns Class list for the SVG line.
 */
export function linkClassName(
  tone: LinkTone,
  emphasis: LinkEmphasis = "none",
  available = true,
): string {
  return [
    "graph-link",
    `link-${tone}`,
    emphasis === "none" ? "" : `is-${emphasis}`,
    available ? "" : "is-unavailable",
  ]
    .filter(Boolean)
    .join(" ");
}

/**
 * CSS classes of a node.
 *
 * @param tone Node category (base, tower...), which sets its colors.
 * @param options Extra visual states.
 * @returns Class list for the SVG group.
 */
export function nodeClassName(
  tone: NodeTone,
  options: { selected?: boolean; dimmed?: boolean; suggested?: boolean } = {},
): string {
  return [
    "graph-node",
    `node-${tone}`,
    options.selected ? "is-selected" : "",
    options.dimmed ? "is-dimmed" : "",
    options.suggested ? "is-suggested" : "",
  ]
    .filter(Boolean)
    .join(" ");
}
