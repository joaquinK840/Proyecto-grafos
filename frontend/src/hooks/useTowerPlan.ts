import { useMemo } from "react";
import { elevatedGraphApi } from "../services/elevatedGraphApi";
import type { ScenarioSummary } from "../types/scenario";
import { useAsyncResource } from "./useAsyncResource";

/**
 * Load the tower planning of the current scenario.
 *
 * @param summary Current scenario (a new summary triggers a new request).
 * @param enabled Only fetch while the towers view is open.
 * @returns `plan` (null when disabled or without scenario), `isLoading`, `error`.
 */
export function useTowerPlan(summary: ScenarioSummary | null, enabled: boolean) {
  const load = useMemo(
    () => (summary && enabled ? () => elevatedGraphApi.getTowerPlan() : null),
    [summary, enabled],
  );
  const { data, isLoading, error } = useAsyncResource(load);
  return { plan: data, isLoading, error };
}
