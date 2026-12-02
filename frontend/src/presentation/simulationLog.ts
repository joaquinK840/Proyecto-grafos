import type { LogEntry, SimulationStatus } from "../types/simulation";
import { formatNumber, formatSeconds } from "./formatters";

/** Visual category of a log line. */
export type LogTone = "info" | "move" | "attack" | "kill" | "end";

/** A log entry translated for the user. */
export interface LogLine {
  time: string;
  text: string;
  tone: LogTone;
}

const SOLDIER_LABELS: Record<string, string> = {
  infantry: "Infantería",
  sniper: "Francotirador",
  artillery: "Artillero",
};

/** Spanish title of every final result. */
export const RESULT_LABELS: Record<SimulationStatus, string> = {
  setup: "Preparación",
  running: "En curso",
  victory_elimination: "Victoria por eliminación",
  defeat: "Derrota",
  victory_resistance: "Victoria por resistencia",
};

/**
 * Read a list of strings from the data of a log entry.
 *
 * @param value Raw value.
 * @returns The list, or an empty list.
 */
function list(value: unknown): string[] {
  return Array.isArray(value) ? value.map(String) : [];
}

/**
 * Explain a convoy decision.
 *
 * @param data Data of a `convoy_decision` entry.
 * @returns Sentence with the corridor, the route and the backtracking rule.
 */
function describeDecision(data: Record<string, unknown>): string {
  let text =
    `El convoy sale de ${String(data.from_vertex)} por ${String(data.corridor_id)} hacia ` +
    `${String(data.next_vertex)}. Ruta planificada ${list(data.route).join(" → ")} ` +
    `(w = ${formatNumber(Number(data.route_cost))}).`;
  if (data.backtrack_avoided) text += " Evitó regresar al vértice anterior.";
  if (data.forced_backtrack) text += " Retroceso forzado: todas las opciones regresaban.";
  return text;
}

/**
 * Translate a log entry into a sentence that explains what happened.
 *
 * @param entry Log entry from the backend.
 * @returns Time label, sentence and visual tone.
 */
export function describeLogEntry(entry: LogEntry): LogLine {
  const data = entry.data;
  const time = `t = ${formatSeconds(entry.time)}`;
  switch (entry.kind) {
    case "simulation_started":
      return {
        time,
        tone: "info",
        text:
          `Inicio: ${list(data.towers).length} torres, ${list(data.soldiers).length} soldados y ` +
          `${list(data.units).length} máquinas en ${String(data.entry)}.`,
      };
    case "convoy_decision":
      return { time, tone: "move", text: describeDecision(data) };
    case "convoy_arrival":
      return { time, tone: "move", text: `El convoy llega a ${String(data.vertex)}.` };
    case "attack":
      return {
        time,
        tone: "attack",
        text:
          `${String(data.tower_id)} · ${SOLDIER_LABELS[String(data.soldier_type)] ?? data.soldier_type} ` +
          `${String(data.soldier_id)} atacó a ${list(data.target_ids).join(", ")} ` +
          `(${formatNumber(Number(data.damage))} de daño).`,
      };
    case "unit_destroyed":
      return {
        time,
        tone: "kill",
        text: `${String(data.unit_id)} destruida por ${String(data.soldier_id)} (+${String(data.reward)}).`,
      };
    case "finished":
      return {
        time,
        tone: "end",
        text: `${RESULT_LABELS[data.result as SimulationStatus] ?? String(data.result)}: ${describeReason(data)}`,
      };
    default:
      return { time, tone: "info", text: entry.kind };
  }
}

/**
 * Spanish reason of a final result.
 *
 * @param data Data of a `finished` entry.
 * @returns Explanation of why the confrontation ended.
 */
function describeReason(data: Record<string, unknown>): string {
  switch (data.result) {
    case "victory_elimination":
      return "todas las máquinas fueron destruidas.";
    case "defeat":
      return `una máquina viva llegó a la salida (${list(data.alive_units).length} sobrevivieron).`;
    case "victory_resistance":
      return `se alcanzó el límite de tiempo sin que el convoy llegara a la salida.`;
    default:
      return String(data.reason ?? "");
  }
}
