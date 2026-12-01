import { request } from "./httpClient";
import type { TowerPlan } from "../types/towerPlan";

/** HTTP calls for the defensive planning use case. */
export const towerPlanningApi = {
  getCurrentPlan: (): Promise<TowerPlan> => request<TowerPlan>("/scenarios/current/tower-plan"),
};
