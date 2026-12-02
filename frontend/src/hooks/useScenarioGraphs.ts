import { useMemo } from "react";
import { graphApi } from "../services/graphApi";
import type { ElevatedGraphData, MazeGraphData } from "../types/graph";
import type { ScenarioSummary } from "../types/scenario";
import { useAsyncResource } from "./useAsyncResource";

/** Both graphs of the loaded scenario. */
export interface ScenarioGraphs {
  ge: ElevatedGraphData;
  gm: MazeGraphData;
}

/**
 * Load GE and GM every time the scenario summary changes.
 *
 * Both graphs are fetched together so switching between views is instant.
 *
 * @param summary Current scenario summary, or `null` when none is loaded.
 * @returns `graphs` (null without scenario), `isLoading` and `error`.
 */
export function useScenarioGraphs(summary: ScenarioSummary | null) {
  const load = useMemo(
    () =>
      summary
        ? async (): Promise<ScenarioGraphs> => {
            const [ge, gm] = await Promise.all([
              graphApi.getElevatedGraph(),
              graphApi.getMazeGraph(),
            ]);
            return { ge, gm };
          }
        : null,
    [summary],
  );
  const { data, isLoading, error } = useAsyncResource(load);
  return { graphs: data, isLoading, error };
}
