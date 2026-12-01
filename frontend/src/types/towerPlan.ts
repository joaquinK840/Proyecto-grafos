/** A selected tower and the corridors it newly covers. */
export interface TowerSelection {
  vertex_id: string;
  access_time: number;
  score: number;
  newly_covered_corridor_ids: string[];
}

/** Result of the GE minimum spanning tree and greedy coverage selection. */
export interface TowerPlan {
  tree_vertex_ids: string[];
  tree_edge_ids: string[];
  access_times: Record<string, number>;
  selected_towers: TowerSelection[];
  covered_corridor_ids: string[];
  covered_total_length: number;
}
