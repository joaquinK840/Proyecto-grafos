import type { SimulationState, SoldierType, TravelMode } from "../types/simulation";
import { ApiError, request } from "./httpClient";

/** A ground transport order as the interface builds it. */
export interface TransportOrder {
  originId: string;
  destinationId: string;
  mode: TravelMode;
  soldierIds: string[];
}

/** A helicopter operation. The backend reserves the full distribution plan. */
export interface FlightOrder {
  helicopterId: string;
  originId: string;
  destinationId: string;
  soldierIds: string[];
}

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
   * Buy a soldier with the budget; it appears at the base.
   *
   * @param soldierType Specialty.
   */
  recruit: (soldierType: SoldierType) =>
    request<SimulationState>("/simulation/soldiers", {
      method: "POST",
      body: JSON.stringify({ soldier_type: soldierType }),
    }),

  /**
   * Buy an engineer; it appears at the base and joins the automatic repair
   * queue of destroyed bridges.
   */
  recruitEngineer: () => request<SimulationState>("/simulation/engineers", { method: "POST" }),

  /**
   * Build a tower on a GE candidate, paying ``tower_cost`` (setup or during
   * the game). A non-candidate, an occupied position or the limit K answer
   * 409 with the reason.
   *
   * @param vertexId GE tower candidate chosen by the player.
   */
  buildTower: (vertexId: string) =>
    request<SimulationState>("/simulation/towers", {
      method: "POST",
      body: JSON.stringify({ vertex_id: vertexId }),
    }),

  /** Buy a helicopter from the fleet configured by the scenario. */
  recruitHelicopter: () => request<SimulationState>("/simulation/helicopters", { method: "POST" }),

  /**
   * Order a ground transport (point 7). A rejected order answers 409 with
   * the reason and does not change the state.
   *
   * @param order Origin, destination, mode and soldiers to move.
   */
  orderTransport: (order: TransportOrder) =>
    request<SimulationState>("/simulation/transports", {
      method: "POST",
      body: JSON.stringify({
        origin_id: order.originId,
        destination_id: order.destinationId,
        mode: order.mode,
        soldier_ids: order.soldierIds,
      }),
    }),

  /** Order a flight, including the empty approach and return to base. */
  orderFlight: (order: FlightOrder) =>
    request<SimulationState>("/simulation/flights", {
      method: "POST",
      body: JSON.stringify({
        helicopter_id: order.helicopterId,
        origin_id: order.originId,
        destination_id: order.destinationId,
        soldier_ids: order.soldierIds,
      }),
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
