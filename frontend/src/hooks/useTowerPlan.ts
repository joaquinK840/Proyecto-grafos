import { useEffect, useState } from "react";
import { towerPlanningApi } from "../services/towerPlanningApi";
import type { ScenarioSummary } from "../types/scenario";
import type { TowerPlan } from "../types/towerPlan";

/** Load the defensive plan whenever a scenario is loaded or refreshed. */
export function useTowerPlan(summary: ScenarioSummary | null) {
  const [plan, setPlan] = useState<TowerPlan | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!summary) {
      setPlan(null);
      setIsLoading(false);
      setError(null);
      return;
    }

    let isCurrent = true;
    setPlan(null);
    setIsLoading(true);
    setError(null);

    towerPlanningApi
      .getCurrentPlan()
      .then((result) => {
        if (isCurrent) setPlan(result);
      })
      .catch((cause: unknown) => {
        if (isCurrent) {
          setError(cause instanceof Error ? cause.message : "No se pudo cargar el plan defensivo.");
        }
      })
      .finally(() => {
        if (isCurrent) setIsLoading(false);
      });

    return () => {
      isCurrent = false;
    };
  }, [summary]);

  return { plan, isLoading, error };
}
