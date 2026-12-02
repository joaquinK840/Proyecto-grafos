import { useMemo, useState } from "react";
import { GitFork, LoaderCircle } from "lucide-react";
import { useSpanningTree } from "../../hooks/useSpanningTree";
import type { ScenarioGraphs } from "../../hooks/useScenarioGraphs";
import { buildElevatedView } from "../../presentation/elevatedGraphView";
import { buildMazeView } from "../../presentation/mazeGraphView";
import { buildSpanningTreeScene } from "../../presentation/spanningTreeView";
import type { GraphKind } from "../../types/graph";
import type { ScenarioSummary } from "../../types/scenario";
import type { TravelMode } from "../../types/spanningTree";
import { EdgeList } from "../graph/EdgeList";
import { GraphCanvas } from "../graph/GraphCanvas";
import { GraphLegend } from "../graph/GraphLegend";
import { VertexDetails } from "../graph/VertexDetails";
import { SpanningTreeSummary } from "../tree/SpanningTreeSummary";
import { EmptyState } from "../ui/EmptyState";
import { Notice } from "../ui/Notice";
import { Panel } from "../ui/Panel";

interface GraphWorkspaceProps {
  kind: GraphKind;
  graphs: ScenarioGraphs;
  summary: ScenarioSummary;
  selectedId: string | null;
  onSelect: (vertexId: string) => void;
  /** Traversal result for this graph, drawn as numbered badges. */
  visitOrder: string[];
}

/**
 * Workspace of the GE and GM views.
 *
 * Draws the selected graph with its legend, vertex details and edge list.
 * On GE it can also open the minimum spanning tree: the area splits in two
 * canvases with the same scale (full graph with the tree edges highlighted
 * on the left, only the tree on the right) so both can be compared vertex
 * by vertex, and a panel with the tree data appears.
 *
 * @param props.kind Graph shown.
 * @param props.graphs Data of both graphs.
 * @param props.summary Scenario summary (fastest GM route, reloads).
 * @param props.selectedId / props.onSelect Shared vertex selection.
 * @param props.visitOrder Last traversal on this graph.
 */
export function GraphWorkspace({
  kind,
  graphs,
  summary,
  selectedId,
  onSelect,
  visitOrder,
}: GraphWorkspaceProps) {
  const [showLabels, setShowLabels] = useState(true);
  const [showTree, setShowTree] = useState(false);
  const [treeMode, setTreeMode] = useState<TravelMode>("foot");
  const treeOpen = kind === "ge" && showTree;
  const { tree, isLoading: treeLoading, error: treeError } = useSpanningTree(
    summary,
    treeMode,
    treeOpen,
  );

  const view = useMemo(
    () =>
      kind === "ge"
        ? buildElevatedView(graphs.ge, treeOpen && tree ? tree.edges.map((edge) => edge.edge_id) : [])
        : buildMazeView(graphs.gm, summary.shortest_maze_route_edges),
    [kind, graphs, summary, treeOpen, tree],
  );
  const treeScene = useMemo(
    () => (treeOpen && tree ? buildSpanningTreeScene(graphs.ge, tree, selectedId) : null),
    [treeOpen, tree, graphs, selectedId],
  );
  const nodes = useMemo(() => {
    const order = new Map(visitOrder.map((id, index) => [id, index + 1]));
    return view.nodes.map((node) => ({ ...node, badge: order.get(node.id) }));
  }, [view, visitOrder]);

  const detail = selectedId ? view.describeVertex(selectedId) : null;
  const canvasHeight = treeOpen ? "h-[26rem]" : "h-[30rem]";

  return (
    <div className="space-y-5">
      <Panel
        title={treeOpen ? "Grafo elevado GE y su árbol de expansión mínima" : view.title}
        description={
          treeOpen
            ? "Misma escala en ambos lados: cada vértice ocupa la misma posición. Toca un vértice para ver su camino desde la base."
            : view.description
        }
        action={
          <div className="flex shrink-0 flex-wrap items-center justify-end gap-3">
            {kind === "ge" && (
              <button
                type="button"
                onClick={() => setShowTree((open) => !open)}
                className={`toggle-button ${treeOpen ? "is-active" : ""}`}
                aria-pressed={treeOpen}
              >
                <GitFork size={15} />
                {treeOpen ? "Ocultar árbol" : "Árbol T_E"}
              </button>
            )}
            <label className="flex items-center gap-2 text-xs text-slate-400">
              <input
                type="checkbox"
                checked={showLabels}
                onChange={(event) => setShowLabels(event.target.checked)}
                className="accent-indigo-500"
              />
              Etiquetas
            </label>
          </div>
        }
      >
        <div className={treeOpen ? "grid gap-4 lg:grid-cols-2" : ""}>
          <div>
            {treeOpen && <p className="canvas-caption">Grafo completo</p>}
            <GraphCanvas
              nodes={nodes}
              links={view.links}
              selectedId={selectedId}
              showLabels={showLabels}
              onSelect={onSelect}
              extent={graphs[kind].vertices}
              heightClass={canvasHeight}
            />
          </div>
          {treeOpen && (
            <div>
              <p className="canvas-caption">Árbol T_E ({treeMode === "foot" ? "tiempo a pie" : "tiempo en moto"})</p>
              {treeScene ? (
                <GraphCanvas
                  nodes={treeScene.nodes}
                  links={treeScene.links}
                  selectedId={selectedId}
                  showLabels={showLabels}
                  onSelect={onSelect}
                  extent={graphs.ge.vertices}
                  heightClass={canvasHeight}
                />
              ) : treeError ? (
                <Notice tone="error">{treeError}</Notice>
              ) : (
                <EmptyState
                  icon={<LoaderCircle size={30} className="animate-spin" />}
                  title={treeLoading ? "Calculando árbol…" : "Árbol no disponible"}
                  description="Prim sobre la componente de la base."
                  heightClass={canvasHeight}
                />
              )}
            </div>
          )}
        </div>
        <GraphLegend items={treeScene ? [...view.legend, ...treeScene.legend.slice(1)] : view.legend} />
      </Panel>

      <div className="grid items-start gap-5 lg:grid-cols-2">
        <VertexDetails detail={detail} onSelect={onSelect} />
        <div className="space-y-5">
          {treeOpen && (
            <SpanningTreeSummary
              tree={tree}
              mode={treeMode}
              onModeChange={setTreeMode}
              selectedId={selectedId}
              onSelect={onSelect}
              isLoading={treeLoading}
              error={treeError}
            />
          )}
          <EdgeList rows={view.edgeRows} />
        </div>
      </div>
    </div>
  );
}
