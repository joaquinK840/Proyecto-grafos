import type { SimulationState, SoldierType } from "../types/simulation";
import { ApiError, request } from "./httpClient";

/** HTTP calls for the confrontation driven by the logical clock. */
export const simulationApi = {
  /** Create (or restart) the confrontation from the loaded scenario. */
  create: () => request<SimulationState>("/simulation", { method: "POST" }),

  /**
   * Current confrontation of the loaded scenario.
   *
   * @returns The state, or `null` when there is none for that scenario (HTTP 409).
   */
  getCurrent: async (): Promise<SimulationState | null> => {
    try {
      return await request<SimulationState>("/simulation");
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 409) return null;
      throw cause;
    }
  },

  /**
   * Place a soldier in a tower before starting (provisional and free).
   *
   * @param towerId Built tower.
   * @param soldierType Specialty.
   */
  placeSoldier: (towerId: string, soldierType: SoldierType) =>
    request<SimulationState>("/simulation/soldiers", {
      method: "POST",
      body: JSON.stringify({ tower_id: towerId, soldier_type: soldierType }),
    }),

  /**
   * Remove a soldier before starting.
   *
   * @param soldierId Soldier to remove.
   */
  removeSoldier: (soldierId: string) =>
    request<SimulationState>(`/simulation/soldiers/${encodeURIComponent(soldierId)}`, {
      method: "DELETE",
    }),

  /** Start the logical clock. */
  start: () => request<SimulationState>("/simulation/start", { method: "POST" }),

  /**
   * Advance the logical clock.
   *
   * @param seconds Logical seconds (0 < seconds <= 60).
   */
  advance: (seconds: number) =>
    request<SimulationState>("/simulation/advance", {
      method: "POST",
      body: JSON.stringify({ seconds }),
    }),
};
