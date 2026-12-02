import type { ElevatedGraphData } from "../types/graph";
import type { CanvasScene, LegendItem } from "../types/graphView";
import type { SpanningTree } from "../types/spanningTree";
import { POSITION_STYLES } from "./elevatedGraphView";
import { formatSeconds } from "./formatters";
import { treePath } from "./treePath";

/**
 * Build the scene of the minimum spanning tree T_E.
 *
 * @param ge GE data (to place the vertices and know the edge types).
 * @param tree Spanning tree returned by the API.
 * @param focusId Selected vertex; its path from the base is highlighted.
 * @returns Scene with every GE vertex (the ones outside the base's
 *          component faded), only the tree edges labeled with their weight,
 *          and D_T(B, p) under every vertex of the tree.
 */
export function buildSpanningTreeScene(
  ge: ElevatedGraphData,
  tree: SpanningTree,
  focusId: string | null,
): CanvasScene {
  const edgeTypes = new Map(ge.edges.map((edge) => [edge.id, edge.connection_type]));
  const focusPath = focusId ? treePath(tree, focusId) : { vertexIds: [], edgeIds: [] };
  const pathEdges = new Set(focusPath.edgeIds);
  const pathVertices = new Set(focusPath.vertexIds);
  const hasFocus = pathVertices.size > 0;

  const legend: LegendItem[] = [
    { kind: "link", tone: "path", emphasis: "highlight", label: "Arista del árbol (peso)" },
    { kind: "link", tone: "path", emphasis: "focus", label: "Camino base → seleccionado" },
    { kind: "node", tone: "transit", label: "Fuera de la componente de la base" },
  ];

  return {
    nodes: ge.vertices.map((vertex) => {
      const inTree = vertex.id in tree.distances;
      const style = POSITION_STYLES[vertex.position_type];
      return {
        id: vertex.id,
        x: vertex.x,
        y: vertex.y,
        tone: inTree ? style.tone : "transit",
        label: vertex.id,
        sublabel: inTree ? `D_T ${formatSeconds(tree.distances[vertex.id])}` : "fuera de T_E",
        tooltip: inTree
          ? `${vertex.id} · ${style.label} · D_T(B, ${vertex.id}) = ${formatSeconds(tree.distances[vertex.id])}`
          : `${vertex.id} · no alcanzable desde la base`,
        dimmed: !inTree || (hasFocus && !pathVertices.has(vertex.id)),
        size: vertex.position_type === "base" ? "large" : "normal",
      };
    }),
    links: tree.edges.map((edge) => ({
      id: edge.edge_id,
      source: edge.parent_id,
      target: edge.child_id,
      tone: edgeTypes.get(edge.edge_id) === "bridge" ? "bridge" : "path",
      label: formatSeconds(edge.weight),
      available: true,
      emphasis: pathEdges.has(edge.edge_id) ? "focus" : "highlight",
    })),
    circles: [],
    legend,
  };
}
