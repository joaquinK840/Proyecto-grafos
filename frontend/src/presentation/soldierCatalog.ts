import type { SoldierType, TravelMode } from "../types/simulation";

/** Spanish name of every specialty. */
export const SOLDIER_LABELS: Record<SoldierType, string> = {
  infantry: "Infantería",
  sniper: "Francotirador",
  artillery: "Artillero",
};

const SOLDIER_TYPES: SoldierType[] = ["infantry", "sniper", "artillery"];

/** Show a soldier in Spanish without repeating its English type in the id. */
export function formatSoldierName(type: SoldierType, id: string): string {
  const number = id.match(/-(\d+)$/)?.[1];
  return number ? `${SOLDIER_LABELS[type]} ${number}` : SOLDIER_LABELS[type];
}

/** Translate a generated soldier id such as `infantry-01` for the interface. */
export function formatSoldierId(id: string): string {
  const type = SOLDIER_TYPES.find((soldierType) => id.startsWith(`${soldierType}-`));
  return type ? formatSoldierName(type, id) : id;
}

/**
 * Spanish name of every soldier, by id.
 *
 * @param soldiers Soldiers with their id and specialty.
 * @returns Map id → name, for example `infantry-01` → `Infantería 01`.
 */
export function soldierNamesOf(soldiers: readonly { id: string; type: SoldierType }[]): Map<string, string> {
  return new Map(soldiers.map((soldier) => [soldier.id, formatSoldierName(soldier.type, soldier.id)]));
}

/** Use singular wording for one soldier and plural for every other count. */
export function formatSoldierCount(count: number): string {
  return `${count} ${count === 1 ? "soldado" : "soldados"}`;
}

/** One buyable specialty as the interface shows it (table of point 5). */
export interface SoldierOption {
  type: SoldierType;
  label: string;
  /** Short summary of damage, frequency and base range. */
  summary: string;
}

/** Buyable specialties, in the order of the project statement. */
export const SOLDIER_OPTIONS: SoldierOption[] = [
  { type: "infantry", label: SOLDIER_LABELS.infantry, summary: "10 daño · 1/s · alcance 5" },
  { type: "sniper", label: SOLDIER_LABELS.sniper, summary: "50 daño · 0,5/s · alcance 20" },
  { type: "artillery", label: SOLDIER_LABELS.artillery, summary: "100 a todas · 0,2/s · alcance 15" },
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
