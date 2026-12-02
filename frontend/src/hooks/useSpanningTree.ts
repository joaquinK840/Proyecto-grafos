import { useMemo } from "react";
import { elevatedGraphApi } from "../services/elevatedGraphApi";
import type { ScenarioSummary } from "../types/scenario";
import type { TravelMode } from "../types/spanningTree";
import { useAsyncResource } from "./useAsyncResource";

/**
 * Load the GE minimum spanning tree on demand.
 *
 * @param summary Current scenario (a new summary triggers a new request).
 * @param mode Edge time used as weight.
 * @param enabled Only fetch while the tree view is open.
 * @returns `tree` (null when disabled or without scenario), `isLoading`, `error`.
 */
export function useSpanningTree(
  summary: ScenarioSummary | null,
  mode: TravelMode,
  enabled: boolean,
) {
  const load = useMemo(
    () => (summary && enabled ? () => elevatedGraphApi.getSpanningTree(mode) : null),
    [summary, mode, enabled],
  );
  const { data, isLoading, error } = useAsyncResource(load);
  return { tree: data, isLoading, error };
}
