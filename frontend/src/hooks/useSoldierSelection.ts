import { useState } from "react";
import type { RosterSoldier, SimulationState } from "../types/simulation";

/** What an order form needs to pick an origin and the soldiers that leave from it. */
export interface SoldierSelection {
  /** Positions with soldiers that can receive an order, the base first. */
  origins: string[];
  /** Chosen origin (the first one while the user has not picked another). */
  originId: string;
  /** Change the origin. */
  setOriginId: (id: string) => void;
  /** Orderable soldiers waiting at the chosen origin. */
  atOrigin: RosterSoldier[];
  /** Ids chosen for the order, always valid for the origin and the capacity. */
  chosen: string[];
  /** Add or remove a soldier, respecting the capacity. */
  toggle: (soldierId: string) => void;
  /** Empty the selection (after an accepted order). */
  clear: () => void;
  /** Number of orderable soldiers at a position. */
  countAt: (positionId: string) => number;
}

/**
 * Tell whether a soldier can receive a new ground or air order.
 *
 * @param soldier Soldier of the roster.
 * @returns True when it stands somewhere and is not travelling or booked by a flight.
 */
export function isOrderable(soldier: RosterSoldier): boolean {
  return soldier.location_id !== null && !soldier.trip_id && !soldier.flight_id;
}

/**
 * Shared soldier selection of the transport and flight forms (points 7 and 9).
 *
 * Keeps the user's raw choices and derives valid values from the current
 * state on every render: if a chosen origin empties or a soldier leaves,
 * the selection adapts without effects.
 *
 * @param state Current confrontation.
 * @param capacity Maximum soldiers of one operation (mode or helicopter).
 * @returns The origins, the chosen soldiers and the actions to change them.
 */
export function useSoldierSelection(state: SimulationState, capacity: number): SoldierSelection {
  const [originChoice, setOriginId] = useState("");
  const [selected, setSelected] = useState<string[]>([]);

  const available = state.soldiers.filter(isOrderable);
  const countAt = (positionId: string) => available.filter((soldier) => soldier.location_id === positionId).length;
  const origins = [...new Set(available.map((soldier) => soldier.location_id as string))].sort((a, b) =>
    a === state.base_id ? -1 : b === state.base_id ? 1 : a.localeCompare(b),
  );
  const originId = origins.includes(originChoice) ? originChoice : (origins[0] ?? "");
  const atOrigin = available.filter((soldier) => soldier.location_id === originId);
  const chosen = selected.filter((id) => atOrigin.some((soldier) => soldier.id === id)).slice(0, capacity);

  return {
    origins,
    originId,
    setOriginId,
    atOrigin,
    chosen,
    toggle: (soldierId) =>
      setSelected(chosen.includes(soldierId) ? chosen.filter((id) => id !== soldierId) : [...chosen, soldierId]),
    clear: () => setSelected([]),
    countAt,
  };
}