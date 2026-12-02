/**
 * API contracts for `GET /api/graphs/ge/spanning-tree`.
 * They mirror the backend `SpanningTreeResponse` schema.
 */

/** Ground transport mode whose edge time is used as weight. */
export type TravelMode = "foot" | "moto";

/** One edge of the tree, oriented from the parent (closer to the base) to the child. */
export interface SpanningTreeEdge {
  edge_id: string;
  parent_id: string;
  child_id: string;
  weight: number;
}

/** Minimum spanning tree T_E rooted at the base. */
export interface SpanningTree {
  root_id: string;
  mode: TravelMode;
  total_weight: number;
  /** Vertices in the order they joined the tree (root first). */
  vertex_ids: string[];
  edges: SpanningTreeEdge[];
  /** D_T(base, vertex): weight from the base following the tree. */
  distances: Record<string, number>;
  /** GE vertices outside the base's component (they cannot be towers). */
  unreachable_vertex_ids: string[];
}
