/**
 * View model shared by the generic canvas components. The adapters in
 * `src/presentation` translate API data (GE, GM, tree, tower plan) into
 * these shapes, so the components never need to know what they draw.
 */
import type { GraphKind } from "./graph";

/** Visual category of a node; each one has its own color. */
export type NodeTone =
  | "base"
  | "tower"
  | "tower-selected"
  | "transit"
  | "heliport"
  | "entry"
  | "exit"
  | "intersection"
  | "convoy"
  | "troop"
  | "troop-stalled"
  | "crew"
  | "helicopter";

/** Visual category of an edge. */
export type LinkTone = "path" | "bridge" | "corridor";

/**
 * Visual state of an edge on top of its tone:
 * - `highlight`: part of a route or of the spanning tree.
 * - `covered` / `uncovered`: corridor watched or not by a tower.
 * - `focus`: related to the element the user selected.
 * - `march` / `march-route`: edge a ground transport is crossing / rest of
 *   its route (point 7), so soldiers and convoy routes never look alike.
 * - `dimmed`: context only, drawn faded.
 */
export type LinkEmphasis =
  | "none"
  | "highlight"
  | "covered"
  | "uncovered"
  | "focus"
  | "march"
  | "march-route"
  | "dimmed";

/** Node radius preset. */
export type NodeSize = "small" | "normal" | "large";

/** A vertex ready to be drawn at its real coordinates. */
export interface CanvasNode {
  /** Unique key inside the scene (may be prefixed when mixing graphs). */
  id: string;
  x: number;
  y: number;
  tone: NodeTone;
  /** Text drawn under the node. */
  label: string;
  /** Text for the native tooltip. */
  tooltip: string;
  /** Optional second line under the label (for example D_T). */
  sublabel?: string;
  /** Optional small badge (traversal or tower order). */
  badge?: string | number;
  /** Optional sprite URL drawn over the node (soldiers, convoy). */
  icon?: string;
  dimmed?: boolean;
  /** Drawn with a dashed ring: a position proposed by the tower plan. */
  suggested?: boolean;
  size?: NodeSize;
}

/** An undirected edge ready to be drawn between two nodes. */
export interface CanvasLink {
  id: string;
  source: string;
  target: string;
  tone: LinkTone;
  /** Short text drawn at the midpoint (times, lengths...). */
  label: string;
  available: boolean;
  emphasis: LinkEmphasis;
  /** Draw the label even when edge labels are hidden (bridge resistance). */
  pinLabel?: boolean;
}

/** A circle in scenario units (for example a surveillance radius). */
export interface CanvasCircle {
  id: string;
  x: number;
  y: number;
  radius: number;
  active: boolean;
}

/** One entry of the legend. */
export type LegendItem =
  | { kind: "node"; tone: NodeTone; suggested?: boolean; label: string }
  | {
      kind: "link";
      tone: LinkTone;
      emphasis?: LinkEmphasis;
      available?: boolean;
      label: string;
    }
  | { kind: "circle"; label: string };

/** Everything a canvas needs to draw. */
export interface CanvasScene {
  nodes: CanvasNode[];
  links: CanvasLink[];
  circles: CanvasCircle[];
  legend: LegendItem[];
}

/** A label/value pair shown in the vertex details. */
export interface DetailField {
  label: string;
  value: string;
}

/** One incident edge of the selected vertex. */
export interface ConnectionItem {
  edgeId: string;
  neighborId: string;
  summary: string;
  available: boolean;
  highlighted: boolean;
}

/** Everything the details panel shows for a vertex. */
export interface VertexDetail {
  id: string;
  typeLabel: string;
  tone: NodeTone;
  fields: DetailField[];
  connections: ConnectionItem[];
}

/** One row of the edge list. */
export interface EdgeRow {
  id: string;
  endpoints: string;
  typeLabel: string;
  metrics: string;
  statusLabel: string;
  available: boolean;
  highlighted: boolean;
}

/** Complete, graph-agnostic description of a GE or GM view. */
export interface GraphView extends CanvasScene {
  kind: GraphKind;
  title: string;
  description: string;
  edgeRows: EdgeRow[];
  vertexIds: string[];
  /** Details of a vertex, or null if the id is not in the graph. */
  describeVertex: (vertexId: string) => VertexDetail | null;
}
