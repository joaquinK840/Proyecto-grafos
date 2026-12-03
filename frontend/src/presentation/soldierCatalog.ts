import type { SoldierType, TravelMode } from "../types/simulation";

/** Spanish name of every specialty. */
export const SOLDIER_LABELS: Record<SoldierType, string> = {
  infantry: "Infantería",
  sniper: "Francotirador",
  artillery: "Artillero",
};

/** One buyable specialty as the interface shows it (table of point 5). */
export interface SoldierOption {
  type: SoldierType;
  label: string;
  /** Purchase price; the backend is the one that charges it. */
  cost: number;
  /** Short summary of damage, frequency and base range. */
  summary: string;
}

/** Buyable specialties, in the order of the project statement. */
export const SOLDIER_OPTIONS: SoldierOption[] = [
  { type: "infantry", label: SOLDIER_LABELS.infantry, cost: 100, summary: "10 daño · 1/s · alcance 5" },
  { type: "sniper", label: SOLDIER_LABELS.sniper, cost: 300, summary: "50 daño · 0,5/s · alcance 20" },
  { type: "artillery", label: SOLDIER_LABELS.artillery, cost: 500, summary: "100 a todas · 0,2/s · alcance 15" },
];

/** Spanish name of every ground transport mode. */
export const TRAVEL_MODE_LABELS: Record<TravelMode, string> = {
  foot: "A pie",
  moto: "Moto",
};

/** Soldiers per operation (point 7): on foot 1, by motorcycle 1 or 2. */
export const TRAVEL_MODE_CAPACITY: Record<TravelMode, number> = {
  foot: 1,
  moto: 2,
};
