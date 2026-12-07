import { useState, type ReactNode } from "react";
import { FileJson, LoaderCircle, Mountain, Route, Timer } from "lucide-react";
import { ScenarioLoadButton } from "../components/forms/ScenarioLoadButton";
import { TraversalPanel } from "../components/graph/TraversalPanel";
import { ViewSelector } from "../components/graph/ViewSelector";
import { TowerMethodNote } from "../components/towers/TowerMethodNote";
import { AppHeader } from "../components/ui/AppHeader";
import { EmptyState } from "../components/ui/EmptyState";
import { Notice } from "../components/ui/Notice";
import { Panel } from "../components/ui/Panel";
import { StatCard } from "../components/ui/StatCard";
import { GraphWorkspace } from "../components/workspaces/GraphWorkspace";
import { SimulationWorkspace } from "../components/workspaces/SimulationWorkspace";
import { TowerPlanWorkspace } from "../components/workspaces/TowerPlanWorkspace";
import { useScenario } from "../hooks/useScenario";
import { useScenarioGraphs } from "../hooks/useScenarioGraphs";
import { formatSeconds, formatRoute } from "../presentation/formatters";
import type { GraphKind } from "../types/graph";
import type { DashboardView } from "../types/view";

/** Traversal result together with the graph it belongs to. */
interface TraversalState {
  kind: GraphKind;
  visitOrder: string[];
}

/**
 * Main page: loads a scenario and lets the user inspect GE, GM, the tower
 * planning and simulate the confrontation.
 *
 * It only composes: data comes from the hooks, drawing and interaction from
 * the workspaces. The view tabs and the "load scenario" button share one row.
 * The simulation workspace lays out its own columns (it owns the simulation
 * state) and, on wide screens, the page shrinks to exactly one screen for it:
 * the scenario cards are hidden and the workspace takes the remaining
 * height, so playing never needs to scroll the page. The other views use
 * the page side column.
 * Local state: active view, selected vertex (GE/GM), last traversal and the
 * error of the last scenario load.
 */
export function GraphDashboard() {
  const scenario = useScenario();
  const summary = scenario.summary;
  const { graphs, isLoading: graphsLoading, error: graphsError } = useScenarioGraphs(summary);
  const [view, setView] = useState<DashboardView>("ge");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [traversal, setTraversal] = useState<TraversalState | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  const error = scenario.error ?? graphsError;
  const isLoading = scenario.isLoading || graphsLoading;
  const graphKind: GraphKind | null = view === "ge" || view === "gm" ? view : null;
  const visitOrder = graphKind && traversal?.kind === graphKind ? traversal.visitOrder : null;
  const candidateCount =
    graphs?.ge.vertices.filter((vertex) => vertex.position_type === "tower_candidate").length ?? 0;

  /**
   * Show another view and clear the selection of the previous one.
   *
   * @param next View to show.
   */
  function changeView(next: DashboardView) {
    setView(next);
    setSelectedId(null);
  }

  /**
   * Load a scenario and reset everything that referred to the old one.
   *
   * @param payload Parsed scenario JSON.
   */
  async function loadScenario(payload: unknown) {
    await scenario.load(payload);
    setSelectedId(null);
    setTraversal(null);
  }

  /**
   * Content of the side column for the views that use the page layout.
   *
   * @returns Traversal panel (GE/GM), method note (towers) or nothing.
   */
  function sideColumn(): ReactNode {
    if (graphKind && graphs) {
      return (
        <Panel
          title="Exploración"
          description={`Recorridos sobre ${graphKind === "ge" ? "GE" : "GM"} desde una posición inicial.`}
        >
          <TraversalPanel
            key={graphKind}
            kind={graphKind}
            vertexIds={graphs[graphKind].vertices.map((vertex) => vertex.id)}
            visitOrder={visitOrder}
            onResult={(order) => setTraversal(order ? { kind: graphKind, visitOrder: order } : null)}
          />
        </Panel>
      );
    }
    return view === "towers" ? <TowerMethodNote /> : null;
  }

  /**
   * Main content of the active view.
   *
   * @returns The workspace of the view, or a placeholder without scenario.
   */
  function mainContent(): ReactNode {
    if (!summary || !graphs) {
      return (
        <Panel title="Sin datos" description="Carga un escenario para visualizar los grafos.">
          <EmptyState
            icon={isLoading ? <LoaderCircle size={34} className="animate-spin" /> : <FileJson size={34} />}
            title={isLoading ? "Cargando…" : "Todavía no hay escenario"}
            description="Pulsa «Cargar escenario» y elige un archivo JSON para construir GE y GM."
          />
        </Panel>
      );
    }
    if (view === "towers") return <TowerPlanWorkspace key={summary.name} graphs={graphs} summary={summary} />;
    if (!graphKind) return null;
    return (
      <GraphWorkspace
        key={graphKind}
        kind={graphKind}
        graphs={graphs}
        summary={summary}
        selectedId={selectedId}
        onSelect={setSelectedId}
        visitOrder={visitOrder ?? []}
      />
    );
  }

  const side = sideColumn();
  const isSimulation = view === "simulation" && summary !== null && graphs !== null;

  return (
    <main className="app-shell">
      <div
        className={
          isSimulation
            ? "mx-auto flex max-w-[1800px] flex-col gap-4 px-4 py-4 sm:px-6 xl:h-screen"
            : "mx-auto max-w-[1500px] space-y-6 px-4 py-5 sm:px-6 lg:px-8 lg:py-7"
        }
      >
        <AppHeader isLoading={isLoading} onRefresh={() => void scenario.refresh()} compact={isSimulation} />

        {!isSimulation && (
          <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            <StatCard
              label="Escenario"
              value={summary?.name ?? "—"}
              detail={summary ? "Cargado en el servidor" : "Sin escenario cargado"}
              icon={<FileJson size={18} />}
              accent="indigo"
            />
            <StatCard
              label="Grafo elevado GE"
              value={summary ? `${summary.ge_vertex_count} · ${summary.ge_edge_count}` : "—"}
              detail={summary ? `Vértices · aristas · base ${summary.base_id}` : "Posiciones y puentes"}
              icon={<Mountain size={18} />}
              accent="amber"
            />
            <StatCard
              label="Laberinto GM"
              value={summary ? `${summary.gm_vertex_count} · ${summary.gm_edge_count}` : "—"}
              detail={summary ? `Vértices · corredores · ${summary.entry_id} → ${summary.exit_id}` : "Corredores del convoy"}
              icon={<Route size={18} />}
              accent="cyan"
            />
            <StatCard
              label="Ruta más rápida GM"
              value={summary ? formatSeconds(summary.shortest_maze_time) : "—"}
              detail={summary ? formatRoute(summary.shortest_maze_route) : "Entrada → salida"}
              icon={<Timer size={18} />}
              accent="emerald"
            />
          </section>
        )}

        {error && <Notice tone="error">{error}</Notice>}

        <div className="flex flex-wrap items-center justify-between gap-3">
          <ViewSelector
            value={view}
            onChange={changeView}
            counts={{
              ge: summary?.ge_vertex_count ?? 0,
              gm: summary?.gm_vertex_count ?? 0,
              towers: candidateCount,
            }}
          />
          <ScenarioLoadButton onLoad={loadScenario} onError={setLoadError} />
        </div>
        {loadError && <Notice tone="error">{loadError}</Notice>}

        {isSimulation && summary && graphs ? (
          <div className="xl:min-h-0 xl:flex-1">
            <SimulationWorkspace graphs={graphs} summary={summary} />
          </div>
        ) : (
          <div className={`grid items-start gap-5 ${side ? "xl:grid-cols-[minmax(0,1fr)_340px]" : ""}`}>
            <div className="min-w-0 space-y-5">{mainContent()}</div>
            {side && <aside className="space-y-4">{side}</aside>}
          </div>
        )}
      </div>
    </main>
  );
}
