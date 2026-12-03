import type { LogEntry, SimulationStatus, TravelMode } from "../types/simulation";
import { formatNumber, formatSeconds } from "./formatters";
import { formatSoldierCount, formatSoldierId, TRAVEL_MODE_LABELS } from "./soldierCatalog";

/** Visual category of a log line. */
export type LogTone = "info" | "move" | "troop" | "warn" | "attack" | "kill" | "end";

/** A log entry translated for the user. */
export interface LogLine {
  time: string;
  text: string;
  tone: LogTone;
}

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

function soldierList(value: unknown): string {
  return list(value).map(formatSoldierId).join(" y ");
}

function sequenceNumber(value: unknown): string {
  const id = String(value);
  const separator = id.lastIndexOf("-");
  return separator < 0 ? id : id.slice(separator + 1);
}

function recordList(value: unknown): Record<string, unknown>[] {
  if (!Array.isArray(value)) return [];
  return value.filter(
    (item): item is Record<string, unknown> =>
      typeof item === "object" && item !== null && !Array.isArray(item),
  );
}

function describeFlightAssignments(value: unknown): string {
  const assignments = recordList(value)
    .map((item) => {
      const soldiers = soldierList(item.soldier_ids);
      return soldiers ? `${String(item.tower_id)} (${soldiers})` : "";
    })
    .filter(Boolean);
  return assignments.length ? ` Distribución reservada: ${assignments.join("; ")}.` : "";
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
    case "simulation_started": {
      const soldiersStarted = list(data.soldiers).length;
      return {
        time,
        tone: "info",
        text:
          `Inicio: ${list(data.towers).length} torres, ${formatSoldierCount(soldiersStarted)} y ` +
          `${list(data.units).length} máquinas en ${String(data.entry)}.`,
      };
    }
    case "convoy_decision":
      return { time, tone: "move", text: describeDecision(data) };
    case "convoy_arrival":
      return { time, tone: "move", text: `El convoy llega a ${String(data.vertex)}.` };
    case "attack":
      return {
        time,
        tone: "attack",
        text:
          `${String(data.tower_id)} · ${formatSoldierId(String(data.soldier_id))} atacó a ` +
          `${list(data.target_ids).join(", ")} ` +
          `(${formatNumber(Number(data.damage))} de daño).`,
      };
    case "unit_destroyed":
      return {
        time,
        tone: "kill",
        text:
          `${String(data.unit_id)} destruida por ${formatSoldierId(String(data.soldier_id))} ` +
          `(+${String(data.reward)}).`,
      };
    case "finished":
      return {
        time,
        tone: "end",
        text: `${RESULT_LABELS[data.result as SimulationStatus] ?? String(data.result)}: ${describeReason(data)}`,
      };
    case "soldier_recruited":
      return {
        time,
        tone: "info",
        text:
          `Compra: ${formatSoldierId(String(data.soldier_id))} aparece en la base ${String(data.base_id)} ` +
          `(−${String(data.cost)}, quedan ${String(data.available)}).`,
      };
    case "transport_ordered":
      return { time, tone: "troop", text: describeOrder(data) };
    case "transport_rerouted":
      return {
        time,
        tone: "warn",
        text:
          `${String(data.trip_id)} recalcula en ${String(data.vertex)}: un tramo de su ruta ya no está ` +
          `disponible. Nueva ruta ${list(data.route).join(" → ")}, llegada t = ` +
          `${formatSeconds(Number(data.arrival_time))}.`,
      };
    case "transport_stalled":
      return {
        time,
        tone: "warn",
        text:
          `${String(data.trip_id)} queda detenido en ${String(data.vertex)}: no hay ruta hacia ` +
          `${String(data.destination)}. Reanudará cuando vuelva la conectividad.`,
      };
    case "transport_resumed":
      return {
        time,
        tone: "troop",
        text:
          `${String(data.trip_id)} reanuda desde ${String(data.vertex)} por ${list(data.route).join(" → ")}.`,
      };
    case "engineer_recruited":
      return {
        time,
        tone: "info",
        text:
          `Compra: ingeniero ${String(data.engineer_id)} aparece en la base ${String(data.base_id)} ` +
          `(−${String(data.cost)}, quedan ${String(data.available)}).`,
      };
    case "helicopter_recruited":
      return {
        time,
        tone: "info",
        text:
          `Compra: Helicóptero ${sequenceNumber(data.helicopter_id)} aparece en la base ${String(data.base_id)} ` +
          `(−${formatNumber(Number(data.cost))}, quedan ${formatNumber(Number(data.available))}).`,
      };
    case "bridge_destroyed":
      return {
        time,
        tone: "warn",
        text:
          `Puente ${String(data.bridge_id)} destruido` +
          (data.trip_id ? `: la moto de ${String(data.trip_id)} terminó de cruzar y su resistencia llegó a 0` : "") +
          `. Ya no admite nuevos cruces; entra a la cola de reparación en el puesto #${String(data.queue_position)}.`,
      };
    case "repair_waiting":
      return {
        time,
        tone: "warn",
        text: data.unreachable
          ? `Reparación en espera: ningún puente de la cola (${list(data.queued).join(", ")}) se puede alcanzar a pie desde la base.`
          : `Reparación en espera: faltan ${String(data.missing)} ingenieros en la base ` +
            `(hay ${String(data.available)} de ${String(data.needed)}) para reparar ${list(data.queued).join(", ")}.`,
      };
    case "repair_dispatched":
      return {
        time,
        tone: "troop",
        text: list(data.route).length
          ? `Cuadrilla ${list(data.engineer_ids).join(" y ")} sale a pie hacia ${String(data.bridge_id)} ` +
            `(trabajará en ${String(data.site)}) por ${list(data.route).join(" → ")}, llegada t = ` +
            `${formatSeconds(Number(data.arrival_time))}.`
          : `Cuadrilla ${list(data.engineer_ids).join(" y ")} empieza en la base a reparar ${String(data.bridge_id)}.`,
      };
    case "repair_started":
      return {
        time,
        tone: "troop",
        text:
          `Cuadrilla en ${String(data.site)}: empieza a reconstruir ${String(data.bridge_id)}, ` +
          `listo en t = ${formatSeconds(Number(data.rebuild_at))}.`,
      };
    case "bridge_rebuilt":
      return {
        time,
        tone: "move",
        text:
          `Puente ${String(data.bridge_id)} reconstruido (resistencia ${String(data.resistance)}): vuelve a ` +
          `estar disponible y los traslados detenidos reintentan. La cuadrilla regresa a la base.`,
      };
    case "engineers_returned":
      return {
        time,
        tone: "info",
        text: `${list(data.engineer_ids).join(" y ")} vuelven a la base tras reparar ${String(data.bridge_id)}: disponibles otra vez.`,
      };
    case "transport_completed":
      return {
        time,
        tone: "troop",
        text: data.is_tower
          ? `${soldierList(data.soldier_ids)} ${list(data.soldier_ids).length === 1 ? "llega" : "llegan"} ` +
            `a la torre ${String(data.destination)}: atacarán desde la siguiente actualización de combate.`
          : `${soldierList(data.soldier_ids)} ${list(data.soldier_ids).length === 1 ? "llega" : "llegan"} ` +
            `a ${String(data.destination)} (no es torre: no atacan).`,
      };
    case "flight_ordered": {
      const flightNumber = sequenceNumber(data.flight_id);
      const helicopterNumber = sequenceNumber(data.helicopter_id);
      const passengers = soldierList(data.soldier_ids);
      const returningSoldiers = list(data.returning_soldier_ids);
      const returnText = soldierList(returningSoldiers);
      return {
        time,
        tone: "troop",
        text:
          `Vuelo ${flightNumber} autorizado con Helicóptero ${helicopterNumber}: recogida en ` +
          `${String(data.origin)} de ${passengers}; torre inicial ${String(data.destination)}. ` +
          `Ruta ${list(data.route).join(" → ")}; finalización estimada t = ` +
          `${formatSeconds(Number(data.arrival_time))}; ` +
          `costo reservado ${formatNumber(Number(data.cost))}.` +
          describeFlightAssignments(data.tower_assignments) +
          (returnText
            ? ` Sin cupo, ${returningSoldiers.length === 1 ? "regresa" : "regresan"} a la base: ${returnText}.`
            : ""),
      };
    }
    case "flight_pickup":
      return {
        time,
        tone: "troop",
        text:
          `Helicóptero recoge en ${String(data.origin)} a ${soldierList(data.soldier_ids)}.`,
      };
    case "flight_distribution": {
      const soldiers = list(data.soldier_ids);
      return {
        time,
        tone: "troop",
        text:
          `${soldierList(soldiers)} ${soldiers.length === 1 ? "desembarca" : "desembarcan"} ` +
          `en la torre ${String(data.tower_id)}.`,
      };
    }
    case "flight_completed": {
      const returnedSoldiers = list(data.returned_soldier_ids);
      const returned = soldierList(returnedSoldiers);
      return {
        time,
        tone: "info",
        text:
          `Vuelo ${sequenceNumber(data.flight_id)} completado: Helicóptero ` +
          `${sequenceNumber(data.helicopter_id)} regresó a la base.` +
          (returned
            ? ` Sin cupo, ${returnedSoldiers.length === 1 ? "volvió" : "volvieron"} ${returned}.`
            : "") +
          ` Operación cobrada: ${formatNumber(Number(data.cost))}; usos restantes: ` +
          `${String(data.uses_remaining)}.`,
      };
    }
    case "flight_cancelled": {
      const returnedSoldiers = list(data.returned_soldier_ids);
      const returned = soldierList(returnedSoldiers);
      return {
        time,
        tone: "warn",
        text:
          `Vuelo ${sequenceNumber(data.flight_id)} cancelado al finalizar la simulación.` +
          (returned
            ? ` ${returnedSoldiers.length === 1 ? "Pasajero a bordo regresó" : "Pasajeros a bordo regresaron"} ` +
              `a la base: ${returned}.`
            : "") +
          ` Operación cobrada: ${formatNumber(Number(data.cost))}; usos restantes: ` +
          `${String(data.uses_remaining)}.`,
      };
    }
    default:
      return { time, tone: "info", text: entry.kind };
  }
}

/**
 * Explain an accepted ground transport.
 *
 * @param data Data of a `transport_ordered` entry.
 * @returns Sentence with mode, soldiers, route, estimated arrival and, when
 *          they apply, the tower places reserved and the towers left.
 */
function describeOrder(data: Record<string, unknown>): string {
  const mode = TRAVEL_MODE_LABELS[data.mode as TravelMode] ?? String(data.mode);
  let text =
    `Traslado ${String(data.trip_id)} (${mode.toLowerCase()}): ${soldierList(data.soldier_ids)} ` +
    `de ${String(data.origin)} a ${String(data.destination)} por ${list(data.route).join(" → ")}, ` +
    `${formatSeconds(Number(data.travel_time))} (llegada t = ${formatSeconds(Number(data.arrival_time))}).`;
  if (data.tower_reserved) text += " Lugar reservado en la torre.";
  const left = list(data.left_towers);
  if (left.length) text += ` Dejan ${left.join(", ")}: no atacan mientras viajan.`;
  return text;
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
