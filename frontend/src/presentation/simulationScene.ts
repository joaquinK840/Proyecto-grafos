import type { ElevatedGraphData, MazeGraphData } from "../types/graph";
import type { CanvasLink, CanvasNode, CanvasScene, LegendItem } from "../types/graphView";
import type { SimulationState } from "../types/simulation";
import { POSITION_STYLES } from "./elevatedGraphView";
import { ROLE_STYLES } from "./mazeGraphView";
import { mazeNodeKey, towerNodeKey } from "./towerPlanView";

/** Short label of each specialty, shown under the tower. */
const SOLDIER_LETTER: Record<string, string> = { infantry: "I", sniper: "F", artillery: "A" };

/** Canvas key of the convoy marker. */
export const CONVOY_NODE_KEY = "convoy";

const LEGEND: LegendItem[] = [
  { kind: "node", tone: "base", label: "Base" },
  { kind: "node", tone: "tower-selected", label: "Torre (soldados)" },
  { kind: "node", tone: "convoy", label: "Convoy" },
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
 *   - the built towers highlighted, with their soldiers as letters
 *     (I = infantry, F = sniper, A = artillery) and a circle with the
 *     largest effective range of their soldiers (active if they attacked);
 *   - the GM corridors: the one being crossed, the planned route and the
 *     part already travelled;
 *   - the convoy as its own node at its interpolated position.
 */
export function buildSimulationScene(
  ge: ElevatedGraphData,
  gm: MazeGraphData,
  state: SimulationState,
  attackingTowers: string[],
): CanvasScene {
  const towers = new Map(state.towers.map((tower) => [tower.id, tower]));
  const attacking = new Set(attackingTowers);
  const planned = consecutivePairs(state.convoy.planned_route);
  const travelled = consecutivePairs(state.convoy.visited);

  const geNodes: CanvasNode[] = ge.vertices.map((vertex) => {
    const tower = towers.get(vertex.id);
    const isBase = vertex.position_type === "base";
    return {
      id: towerNodeKey(vertex.id),
      x: vertex.x,
      y: vertex.y,
      tone: tower ? "tower-selected" : POSITION_STYLES[vertex.position_type].tone,
      label: vertex.id,
      sublabel: tower?.soldiers.length
        ? tower.soldiers.map((soldier) => SOLDIER_LETTER[soldier.type]).join("·")
        : isBase ? "Base" : undefined,
      badge: tower?.soldiers.length || undefined,
      tooltip: tower
        ? `Torre ${vertex.id} · ${tower.soldiers.length}/3 soldados`
        : `${vertex.id} · ${POSITION_STYLES[vertex.position_type].label}`,
      dimmed: !tower && !isBase,
      size: tower || isBase ? "large" : "small",
    };
  });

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
    size: "large",
  };

  const links: CanvasLink[] = [
    ...ge.edges.map((edge) => ({
      id: `ge-edge:${edge.id}`,
      source: towerNodeKey(edge.v1),
      target: towerNodeKey(edge.v2),
      tone: edge.connection_type === "bridge" ? ("bridge" as const) : ("path" as const),
      label: "",
      available: edge.available,
      emphasis: "dimmed" as const,
    })),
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
  ];

  return {
    nodes: [...gmNodes, ...geNodes, convoyNode],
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
