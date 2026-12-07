import type { TravelMode } from "../types/simulation";
import type { SpanningTree } from "../types/spanningTree";
import type { TowerPlan } from "../types/towerPlan";
import { request } from "./httpClient";

/** HTTP calls for the operations that only exist on GE (`/api/graphs/ge/...`). */
export const elevatedGraphApi = {
  /**
   * Minimum spanning tree T_E rooted at the base.
   *
   * @param mode Edge time used as weight ("foot" is the one of the statement).
   */
  getSpanningTree: (mode: TravelMode) =>
    request<SpanningTree>(`/graphs/ge/spanning-tree?mode=${mode}`),

  /** Iterative tower selection of the loaded scenario. */
  getTowerPlan: () => request<TowerPlan>("/graphs/ge/tower-plan"),
};
