import type { ElevatedGraphData, MazeGraphData } from "../types/graph";
import type { CanvasNode, CanvasScene, LegendItem } from "../types/graphView";
import type { SelectedTower, TowerPlan } from "../types/towerPlan";
import { POSITION_STYLES, describeTowerData } from "./elevatedGraphView";
import { formatNumber } from "./formatters";
import { ROLE_STYLES } from "./mazeGraphView";

const GE_PREFIX = "ge:";
const GM_PREFIX = "gm:";

/** Options of the tower planning scene. */
export interface TowerSceneOptions {
  /** How many towers (in choice order) are shown as built. */
  step: number;
  /** GE vertex the user selected, or null. */
  focusId: string | null;
  showRadii: boolean;
  showElevatedEdges: boolean;
}

/** Coverage reached after the first `step` towers. */
export interface StepCoverage {
  coveredIds: Set<string>;
  coveredLength: number;
  ratio: number;
}

/**
 * Canvas key of a GE vertex in the tower scene. Both graphs are drawn
 * together and their ids may collide, so keys are prefixed.
 *
 * @param vertexId GE vertex identifier.
 * @returns For example `ge:T1`.
 */
export function towerNodeKey(vertexId: string): string {
  return `${GE_PREFIX}${vertexId}`;
}

/**
 * Canvas key of a GM vertex or corridor when both graphs share a scene.
 *
 * @param id GM vertex or corridor identifier.
 * @returns For example `gm:IN`.
 */
export function mazeNodeKey(id: string): string {
  return `${GM_PREFIX}${id}`;
}

/**
 * Recover the GE vertex id from a canvas key.
 *
 * @param nodeKey Key received from the canvas.
 * @returns The GE vertex id, or null for GM nodes.
 */
export function parseTowerNodeKey(nodeKey: string): string | null {
  return nodeKey.startsWith(GE_PREFIX) ? nodeKey.slice(GE_PREFIX.length) : null;
}

/**
 * Towers already built at a given step.
 *
 * @param plan Tower plan.
 * @param step Number of towers shown.
 * @returns Towers whose order is <= step.
 */
export function towersUpTo(plan: TowerPlan, step: number): SelectedTower[] {
  return plan.towers.filter((tower) => tower.order <= step);
}

/**
 * Coverage after the first `step` towers.
 *
 * @param plan Tower plan.
 * @param step Number of towers shown.
 * @returns Covered corridor ids, covered length and ratio over the total.
 *
 * How it works: each tower lists the corridors it covered for the first
 * time, so the coverage at a step is the union of those lists; no coverage
 * is recomputed from geometry here.
 */
export function coverageAtStep(plan: TowerPlan, step: number): StepCoverage {
  const towers = towersUpTo(plan, step);
  const coveredLength = towers.reduce((sum, tower) => sum + tower.new_coverage_length, 0);
  return {
    coveredIds: new Set(towers.flatMap((tower) => tower.new_corridor_ids)),
    coveredLength,
    ratio: plan.total_length ? coveredLength / plan.total_length : 0,
  };
}

/**
 * Build the combined GE + GM scene of the tower planning.
 *
 * @param ge GE data (positions, tower data and paths).
 * @param gm GM data (corridors to watch).
 * @param plan Tower plan returned by the API.
 * @param options Step, focused vertex and visible layers.
 * @returns Scene where:
 *   - the base is drawn larger in its own color;
 *   - built towers are highlighted and numbered in choice order, the other
 *     candidates are faded;
 *   - GM corridors are colored as watched / not watched at this step, and
 *     the ones watched by the focused tower are drawn in the focus color;
 *   - surveillance radii are drawn around the built towers.
 */
export function buildTowerScene(
  ge: ElevatedGraphData,
  gm: MazeGraphData,
  plan: TowerPlan,
  options: TowerSceneOptions,
): CanvasScene {
  const built = new Map(towersUpTo(plan, options.step).map((tower) => [tower.vertex_id, tower]));
  const { coveredIds } = coverageAtStep(plan, options.step);
  const focusedTower = plan.towers.find((tower) => tower.vertex_id === options.focusId);
  const focusCorridors = new Set(
    focusedTower && built.has(focusedTower.vertex_id) ? focusedTower.watched_corridor_ids : [],
  );

  const geNodes: CanvasNode[] = ge.vertices.map((vertex) => {
    const tower = built.get(vertex.id);
    const isBase = vertex.position_type === "base";
    const isCandidate = vertex.position_type === "tower_candidate";
    return {
      id: towerNodeKey(vertex.id),
      x: vertex.x,
      y: vertex.y,
      tone: tower ? "tower-selected" : POSITION_STYLES[vertex.position_type].tone,
      label: vertex.id,
      sublabel: isBase ? "Base" : tower ? `S ${formatNumber(tower.score)}` : undefined,
      badge: tower?.order,
      tooltip: [
        vertex.id,
        tower ? `Torre #${tower.order} · S ${formatNumber(tower.score)}` : POSITION_STYLES[vertex.position_type].label,
        describeTowerData(vertex),
      ]
        .filter(Boolean)
        .join(" · "),
      dimmed: !isBase && !tower && !(isCandidate && vertex.id === options.focusId),
      size: isBase || tower ? "large" : "normal",
    };
  });

  const gmNodes: CanvasNode[] = gm.vertices.map((vertex) => ({
    id: mazeNodeKey(vertex.id),
    x: vertex.x,
    y: vertex.y,
    tone: ROLE_STYLES[vertex.role].tone,
    label: vertex.id,
    tooltip: `${vertex.id} · ${ROLE_STYLES[vertex.role].label} (GM)`,
    size: "small",
  }));

  const focusedVertex = ge.vertices.find((vertex) => vertex.id === options.focusId);
  const circleVertices = ge.vertices.filter(
    (vertex) =>
      vertex.surveillance_radius !== null &&
      ((options.showRadii && built.has(vertex.id)) || vertex.id === focusedVertex?.id),
  );

  const legend: LegendItem[] = [
    { kind: "node", tone: "base", label: "Base" },
    { kind: "node", tone: "tower-selected", label: "Torre elegida (orden)" },
    { kind: "node", tone: "tower", label: "Candidato no elegido" },
    { kind: "link", tone: "corridor", emphasis: "covered", label: "Corredor vigilado" },
    { kind: "link", tone: "corridor", emphasis: "uncovered", label: "Corredor sin vigilancia" },
    { kind: "link", tone: "corridor", emphasis: "focus", label: "Vigilado por la torre seleccionada" },
    { kind: "circle", label: "Radio de vigilancia R_V" },
  ];
  if (options.showElevatedEdges) {
    legend.push({ kind: "link", tone: "path", emphasis: "dimmed", label: "Caminos GE" });
  }

  return {
    nodes: [...gmNodes, ...geNodes],
    links: [
      ...(options.showElevatedEdges
        ? ge.edges.map((edge) => ({
            id: `${GE_PREFIX}${edge.id}`,
            source: towerNodeKey(edge.v1),
            target: towerNodeKey(edge.v2),
            tone: edge.connection_type === "bridge" ? ("bridge" as const) : ("path" as const),
            label: "",
            available: edge.available,
            emphasis: "dimmed" as const,
          }))
        : []),
      ...gm.edges.map((edge) => ({
        id: mazeNodeKey(edge.id),
        source: mazeNodeKey(edge.v1),
        target: mazeNodeKey(edge.v2),
        tone: "corridor" as const,
        label: `${edge.id} · l ${formatNumber(edge.length)}`,
        available: edge.available,
        emphasis: focusCorridors.has(edge.id)
          ? ("focus" as const)
          : coveredIds.has(edge.id)
            ? ("covered" as const)
            : ("uncovered" as const),
      })),
    ],
    circles: circleVertices.map((vertex) => ({
      id: vertex.id,
      x: vertex.x,
      y: vertex.y,
      radius: vertex.surveillance_radius ?? 0,
      active: vertex.id === options.focusId,
    })),
    legend,
  };
}
