/**
 * API contracts for `GET /api/graphs/ge/tower-plan`.
 * They mirror the backend `TowerPlanResponse` schema.
 */
import type { SpanningTree } from "./spanningTree";

/** A tower chosen by the iterative selection. */
export interface SelectedTower {
  vertex_id: string;
  /** 1 = first tower chosen. */
  order: number;
  /** S(p) at the moment it was chosen. */
  score: number;
  /** D_T(B, p). */
  tree_distance: number;
  surveillance_radius: number | null;
  height: number | null;
  /** C(p): corridor length it covered for the first time. */
  new_coverage_length: number;
  new_corridor_ids: string[];
  watched_corridor_ids: string[];
}

/** Result of the tower planning (point 4). */
export interface TowerPlan {
  tower_limit: number;
  reference_time: number;
  towers: SelectedTower[];
  covered_corridor_ids: string[];
  uncovered_corridor_ids: string[];
  covered_length: number;
  total_length: number;
  coverage_ratio: number;
  tree: SpanningTree;
}
