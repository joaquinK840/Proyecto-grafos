import type { ElevatedGraphData, MazeGraphData } from "../types/graph";
import type { CanvasLink, CanvasNode, CanvasScene, LegendItem } from "../types/graphView";
import type { SimulationState } from "../types/simulation";
import { FLIGHT_STATUS_LABELS } from "./flightStatus";
import { formatRoute, sequenceNumber } from "./formatters";
import { formatSoldierCount, soldierNamesOf } from "./soldierCatalog";
import {
  convoySprite,
  ENGINEER_SPRITE,
  HELICOPTER_SPRITE,
  SOLDIER_SPRITES,
} from "./unitSprites";
import { POSITION_STYLES } from "./elevatedGraphView";
import { ROLE_STYLES } from "./mazeGraphView";
import { mazeNodeKey, towerNodeKey } from "./towerPlanView";

/** Short label of each specialty, shown under the tower. */
const SOLDIER_LETTER: Record<string, string> = { infantry: "I", sniper: "F", artillery: "A" };

/** Canvas key of the convoy marker. */
export const CONVOY_NODE_KEY = "convoy";

/** Canvas key of the marker of a ground transport. */
export const tripNodeKey = (tripId: string) => `trip:${tripId}`;
/** Canvas key of a helicopter flight marker. */
export const flightNodeKey = (flightId: string) => `flight:${flightId}`;

const LEGEND: LegendItem[] = [
  { kind: "node", tone: "base", label: "Base" },
  { kind: "node", tone: "tower-selected", label: "Torre (soldados)" },
  { kind: "node", tone: "tower", label: "Candidata: clic para construir" },
  { kind: "node", tone: "tower", suggested: true, label: "Candidata sugerida por el plan" },
  { kind: "node", tone: "convoy", label: "Convoy" },
  { kind: "node", tone: "troop", label: "Traslado en curso" },
  { kind: "node", tone: "troop-stalled", label: "Traslado detenido" },
  { kind: "node", tone: "helicopter", label: "Helicóptero" },
  { kind: "node", tone: "crew", label: "Cuadrilla de ingenieros" },
  { kind: "link", tone: "bridge", label: "Puente (resistencia actual/máx)" },
  { kind: "link", tone: "bridge", available: false, label: "Puente destruido" },
  { kind: "link", tone: "path", emphasis: "march", label: "Tramo del traslado" },
  { kind: "link", tone: "path", emphasis: "march-route", label: "Ruta restante del traslado" },
  { kind: "link", tone: "path", emphasis: "march", label: "Tramo aéreo" },
  { kind: "link", tone: "corridor", emphasis: "focus", label: "Corredor actual" },
  { kind: "link", tone: "corridor", emphasis: "highlight", label: "Ruta planificada" },
  { kind: "link", tone: "corridor", emphasis: "covered", label: "Recorrido" },
  { kind: "circle", label: "Alcance efectivo R_ef (resaltado si atacó)" },
];

/**
 * Pairs of consecutive vertices of a path, as unordered keys.
 *
 * @param path Vertex ids in order.
 * @returns Set of "a|b" keys with a < b, to match undirected corridors.
 */
function consecutivePairs(path: string[]): Set<string> {
  const pairs = new Set<string>();
  for (let index = 1; index < path.length; index += 1) {
    const [a, b] = [path[index - 1], path[index]].sort();
    pairs.add(`${a}|${b}`);
  }
  return pairs;
}

/**
 * Build the scene of the running confrontation on the shared plane.
 *
 * @param ge GE data (positions).
 * @param gm GM data (corridors).
 * @param state Current simulation state.
 * @param attackingTowers Towers that attacked during the last advance.
 * @returns Scene with:
 *   - the free tower candidates visible (the player clicks one to build
 *     it) and the ones proposed by the plan of point 4 with a dashed ring;
 *   - the built towers highlighted, with their soldiers as letters
 *     (I = infantry, F = sniper, A = artillery) and a circle with the
 *     largest effective range of their soldiers (active if they attacked);
 *   - the GM corridors: the one being crossed, the planned route and the
 *     part already travelled;
 *   - the convoy as its own node at its interpolated position, with the
 *     sprite of its strongest living machine;
 *   - every ground trip as its own node on its GE edge: soldier transports
 *     with the sprite of their first soldier, repair crews in their own
 *     color, stalled trips in yellow; the edge being crossed and the rest of
 *     the route highlighted;
 *   - every bridge with its live resistance ("e06 3/4", always visible),
 *     taken from the simulation state (not from the static GE), and drawn
 *     as unavailable while destroyed;
 *   - how many soldiers wait at the base or at other positions.
 */
export function buildSimulationScene(
  ge: ElevatedGraphData,
  gm: MazeGraphData,
  state: SimulationState,
  attackingTowers: string[],
): CanvasScene {
  const towers = new Map(state.towers.map((tower) => [tower.id, tower]));
  const attacking = new Set(attackingTowers);
  const suggested = new Set(state.suggested_tower_ids);
  const planned = consecutivePairs(state.convoy.planned_route);
  const travelled = consecutivePairs(state.convoy.visited);
  const tripLegs = new Set(state.trips.map((trip) => trip.edge_id).filter((id): id is string => id !== null));
  const tripRoutes = new Set(state.trips.flatMap((trip) => [...consecutivePairs(trip.route.slice(1))]));
  const soldierTypes = new Map(state.soldiers.map((soldier) => [soldier.id, soldier.type]));
  const soldierNames = soldierNamesOf(state.soldiers);
  const waiting = new Map<string, number>();
  for (const soldier of state.soldiers) {
    if (soldier.status === "at_base" || soldier.status === "at_position") {
      const at = String(soldier.location_id);
      waiting.set(at, (waiting.get(at) ?? 0) + 1);
    }
  }

  const geNodes: CanvasNode[] = ge.vertices.map((vertex) => {
    const tower = towers.get(vertex.id);
    const isBase = vertex.position_type === "base";
    const isCandidate = vertex.position_type === "tower_candidate";
    const isSuggested = !tower && suggested.has(vertex.id);
    const idle = waiting.get(vertex.id) ?? 0;
    const waitingLabel = formatSoldierCount(idle);
    const baseLabel = `${waitingLabel} ${idle === 1 ? "listo" : "listos"}`;
    const positionLabel = `${waitingLabel} esperando`;
    return {
      id: towerNodeKey(vertex.id),
      x: vertex.x,
      y: vertex.y,
      tone: tower ? "tower-selected" : POSITION_STYLES[vertex.position_type].tone,
      label: vertex.id,
      sublabel: tower?.soldiers.length
        ? tower.soldiers.map((soldier) => SOLDIER_LETTER[soldier.type]).join("·")
        : isBase ? `Base${idle ? ` · ${baseLabel}` : ""}` : idle ? positionLabel : undefined,
      badge: tower?.soldiers.length || idle || undefined,
      tooltip: tower
        ? `Torre ${vertex.id} · ${tower.soldiers.length}/3 soldados · ${tower.reservations.length} en camino`
        : `${vertex.id} · ${POSITION_STYLES[vertex.position_type].label}` +
          `${isSuggested ? " · sugerida por el plan" : ""} · ${waitingLabel}`,
      dimmed: !tower && !isBase && !isCandidate && idle === 0,
      suggested: isSuggested,
      size: tower || isBase ? "large" : "small",
    };
  });

  const tripNodes: CanvasNode[] = state.trips.map((trip) => {
    const stalled = trip.status === "stalled";
    const isCrew = trip.purpose !== "transport";
    const firstType = soldierTypes.get(trip.unit_ids[0]);
    return {
      id: tripNodeKey(trip.id),
      x: trip.x,
      y: trip.y,
      tone: stalled ? "troop-stalled" : isCrew ? "crew" : "troop",
      label: isCrew
        ? `Ingenieros (${trip.unit_ids.length})`
        : trip.unit_ids.length === 2
          ? "2 soldados"
          : soldierNames.get(trip.unit_ids[0]) ?? trip.unit_ids[0],
      sublabel: stalled ? `detenido → ${trip.destination_id}` : `→ ${trip.destination_id}`,
      tooltip:
        `${trip.id} · ${trip.mode === "moto" ? "moto" : "a pie"} · ` +
        `${trip.unit_ids.map((id) => soldierNames.get(id) ?? id).join(", ")}`,
      icon: isCrew ? ENGINEER_SPRITE : firstType ? SOLDIER_SPRITES[firstType] : undefined,
      size: "normal",
    };
  });
  const flightNodes: CanvasNode[] = state.flights.map((flight) => {
    const flightNumber = sequenceNumber(flight.id);
    const helicopterNumber = sequenceNumber(flight.helicopter_id);
    const status = FLIGHT_STATUS_LABELS[flight.status].short;
    const passengers = flight.unit_ids
      .map((id) => soldierNames.get(id) ?? "Soldado")
      .join(", ");
    const passengerCount = flight.unit_ids.length;
    return {
      id: flightNodeKey(flight.id),
      x: flight.x,
      y: flight.y,
      tone: "helicopter",
      label: `Vuelo ${flightNumber}`,
      sublabel: `${formatSoldierCount(passengerCount)} · ${status}`,
      tooltip: `Vuelo ${flightNumber} · Helicóptero ${helicopterNumber} · ${passengers} · ruta ${formatRoute(flight.route)}`,
      badge: flight.unit_ids.length,
      icon: HELICOPTER_SPRITE,
      size: "normal",
    };
  });
  const bridges = new Map(state.bridges.map((bridge) => [bridge.id, bridge]));

  const gmNodes: CanvasNode[] = gm.vertices.map((vertex) => ({
    id: mazeNodeKey(vertex.id),
    x: vertex.x,
    y: vertex.y,
    tone: ROLE_STYLES[vertex.role].tone,
    label: vertex.id,
    tooltip: `${vertex.id} · ${ROLE_STYLES[vertex.role].label}`,
    size: "small",
  }));

  const convoyNode: CanvasNode = {
    id: CONVOY_NODE_KEY,
    x: state.convoy.x,
    y: state.convoy.y,
    tone: "convoy",
    label: "Convoy",
    sublabel: `${state.convoy.alive_count} vivas`,
    tooltip: `Convoy · ${state.convoy.alive_count} máquinas vivas`,
    dimmed: state.convoy.alive_count === 0,
    icon: convoySprite(state.convoy.units),
    size: "large",
  };

  const links: CanvasLink[] = [
    ...ge.edges.map((edge) => {
      const bridge = bridges.get(edge.id);
      return {
        id: `ge-edge:${edge.id}`,
        source: towerNodeKey(edge.v1),
        target: towerNodeKey(edge.v2),
        tone: bridge ? ("bridge" as const) : ("path" as const),
        label: bridge ? `${edge.id} ${bridge.current_resistance}/${bridge.max_resistance}` : "",
        available: bridge ? !bridge.destroyed && edge.available : edge.available,
        pinLabel: Boolean(bridge),
        emphasis: tripLegs.has(edge.id)
          ? ("march" as const)
          : tripRoutes.has([edge.v1, edge.v2].sort().join("|"))
            ? ("march-route" as const)
            : bridge ? ("none" as const) : ("dimmed" as const),
      };
    }),
    ...gm.edges.map((edge) => {
      const pair = [edge.v1, edge.v2].sort().join("|");
      const emphasis =
        edge.id === state.convoy.corridor_id
          ? ("focus" as const)
          : planned.has(pair)
            ? ("highlight" as const)
            : travelled.has(pair)
              ? ("covered" as const)
              : ("none" as const);
      return {
        id: mazeNodeKey(edge.id),
        source: mazeNodeKey(edge.v1),
        target: mazeNodeKey(edge.v2),
        tone: "corridor" as const,
        label: edge.id,
        available: edge.available,
        emphasis,
      };
    }),
    ...state.flights
      .filter((flight) => flight.next_vertex_id !== null)
      .map((flight) => ({
        id: `flight-leg:${flight.id}`,
        source: flightNodeKey(flight.id),
        target: towerNodeKey(String(flight.next_vertex_id)),
        tone: "path" as const,
        label: "",
        available: true,
        emphasis: "march" as const,
      })),
  ];

  return {
    nodes: [...gmNodes, ...geNodes, ...tripNodes, ...flightNodes, convoyNode],
    links,
    circles: state.towers
      .filter((tower) => tower.soldiers.length > 0)
      .map((tower) => ({
        id: tower.id,
        x: tower.x,
        y: tower.y,
        radius: Math.max(...tower.soldiers.map((soldier) => soldier.effective_range)),
        active: attacking.has(tower.id),
      })),
    legend: LEGEND,
  };
}
