import type { SimulationStatus } from "../types/simulation";

/** Spanish title of every state of the confrontation (point 11). */
export const RESULT_LABELS: Record<SimulationStatus, string> = {
  setup: "Preparación",
  running: "En curso",
  defeat: "Derrota",
  victory_resistance: "Victoria por resistencia",
};

/** Explanation of each final result (point 11); shared by the banner and the log. */
export const RESULT_DETAILS: Partial<Record<SimulationStatus, string>> = {
  defeat: "Una oleada llegó a la salida del laberinto con máquinas vivas.",
  victory_resistance: "Se resistieron todas las oleadas hasta el límite de tiempo.",
};