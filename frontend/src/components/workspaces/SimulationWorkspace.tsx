import { useMemo, useState } from "react";
import { LoaderCircle } from "lucide-react";
import type { ScenarioGraphs } from "../../hooks/useScenarioGraphs";
import { useSimulation } from "../../hooks/useSimulation";
import { buildSimulationScene } from "../../presentation/simulationScene";
import { parseTowerNodeKey, towerNodeKey } from "../../presentation/towerPlanView";
import type { ScenarioSummary } from "../../types/scenario";
import { GraphCanvas } from "../graph/GraphCanvas";
import { GraphLegend } from "../graph/GraphLegend";
import { BridgePanel } from "../simulation/BridgePanel";
import { BudgetSummary } from "../simulation/BudgetSummary";
import { ConvoyPanel } from "../simulation/ConvoyPanel";
import { EventLog } from "../simulation/EventLog";
import { FlightOrderPanel } from "../simulation/FlightOrderPanel";
import { MatchCounters } from "../simulation/MatchCounters";
import { RecruitPanel } from "../simulation/RecruitPanel";
import { ResultBanner } from "../simulation/ResultBanner";
import { SimulationControls } from "../simulation/SimulationControls";
import { TowerBuildPanel } from "../simulation/TowerBuildPanel";
import { TowerStatusPanel } from "../simulation/TowerStatusPanel";
import { TransportOrderPanel } from "../simulation/TransportOrderPanel";
import { EmptyState } from "../ui/EmptyState";
import { Notice } from "../ui/Notice";
import { Panel } from "../ui/Panel";
import { TabbedPanel } from "../ui/TabbedPanel";

/** Tabs of the order column. */
type OrderTab = "recruit" | "towers" | "transport" | "flight";
/** Tabs of the status column. */
type StatusTab = "convoy" | "towers" | "bridges";

interface SimulationWorkspaceProps {
  graphs: ScenarioGraphs;
  summary: ScenarioSummary;
}

/**
 * Workspace of the confrontation driven by the logical clock (point 11).
 *
 * Everything fits in one screen (from the ``xl`` breakpoint the workspace
 * takes the height its parent gives it and every column scrolls inside,
 * never the page):
 * - left: the budget, always visible, and the orders in tabs: purchase of
 *   soldiers, engineers and helicopters; construction of towers (clicking a
 *   candidate on the plane opens this tab; the plan of point 4 is only a
 *   suggestion); ground transports (point 7); flights (point 9);
 * - center: the elapsed time (mm:ss) and wave counters, the shared plane
 *   (towers, effective ranges, the current wave moving along its route,
 *   soldiers travelling over GE), the playback controls and, once
 *   finished, the result;
 * - right: the status in tabs (current wave and its health, towers with
 *   troops and recharge, bridges and repairs, point 8) and the
 *   chronological log below.
 * On smaller screens the columns stack and the page scrolls as usual.
 * Purchases and orders are allowed before and during the confrontation.
 *
 * @param props.graphs Data of both graphs.
 * @param props.summary Loaded scenario (a different one restarts the confrontation).
 */
export function SimulationWorkspace({ graphs, summary }: SimulationWorkspaceProps) {
  const simulation = useSimulation(summary);
  const [showLabels, setShowLabels] = useState(false);
  const [selectedSite, setSelectedSite] = useState<string | null>(null);
  const [orderTab, setOrderTab] = useState<OrderTab>("recruit");
  const [statusTab, setStatusTab] = useState<StatusTab>("convoy");
  const { state } = simulation;

  const scene = useMemo(
    () => (state ? buildSimulationScene(graphs.ge, graphs.gm, state, simulation.attackingTowers) : null),
    [graphs, state, simulation.attackingTowers],
  );
  const extent = useMemo(() => [...graphs.ge.vertices, ...graphs.gm.vertices], [graphs]);

  if (!state || !scene) {
    return (
      <Panel title="Simulación" description="Preparando el enfrentamiento…">
        {simulation.error ? (
          <Notice tone="error">{simulation.error}</Notice>
        ) : (
          <EmptyState
            icon={<LoaderCircle size={30} className="animate-spin" />}
            title="Creando la simulación"
            description="Oleada 1 en la entrada, sin torres y reloj en t = 0."
            heightClass="h-[32rem]"
          />
        )}
      </Panel>
    );
  }

  const canCommand = state.status === "setup" || state.status === "running";

  /**
   * Select a GE position clicked on the plane; a tower candidate also opens
   * the construction tab so the player can build it right away.
   *
   * @param nodeKey Canvas key of the clicked node.
   */
  function selectOnPlane(nodeKey: string) {
    const vertexId = parseTowerNodeKey(nodeKey);
    setSelectedSite(vertexId);
    const vertex = graphs.ge.vertices.find((position) => position.id === vertexId);
    if (vertex?.position_type === "tower_candidate") setOrderTab("towers");
  }

  const mannedTowers = state.towers.filter((tower) => tower.soldiers.length > 0).length;
  const brokenBridges = state.bridges.filter((bridge) => bridge.destroyed).length;

  return (
    <div className="grid gap-4 xl:h-full xl:min-h-0 xl:grid-cols-[310px_minmax(0,1fr)_290px] 2xl:grid-cols-[340px_minmax(0,1fr)_330px]">
      <div className="flex min-w-0 flex-col gap-3 xl:min-h-0">
        <BudgetSummary budget={state.budget} rewards={state.rewards} />
        <TabbedPanel<OrderTab>
          label="Órdenes"
          className="xl:flex-1"
          active={orderTab}
          onChange={setOrderTab}
          tabs={[
            {
              id: "recruit",
              label: "Comprar",
              content: (
                <RecruitPanel
                  budget={state.budget}
                  baseId={state.base_id}
                  repairs={state.repairs}
                  soldierPurchaseCosts={state.soldier_purchase_costs}
                  helicopterCount={state.helicopters.length}
                  helicopterSettings={state.helicopter_settings}
                  enabled={canCommand}
                  onRecruit={(soldierType) => void simulation.recruit(soldierType)}
                  onRecruitEngineer={() => void simulation.recruitEngineer()}
                  onRecruitHelicopter={() => void simulation.recruitHelicopter()}
                />
              ),
            },
            {
              id: "towers",
              label: "Torres",
              badge: `${state.towers.length}/${state.tower_settings.limit}`,
              content: (
                <TowerBuildPanel
                  state={state}
                  positions={graphs.ge.vertices}
                  selectedId={selectedSite}
                  enabled={canCommand}
                  onSelect={setSelectedSite}
                  onBuild={(vertexId) => void simulation.buildTower(vertexId)}
                />
              ),
            },
            {
              id: "transport",
              label: "Traslado",
              badge: state.trips.length || undefined,
              content: (
                <TransportOrderPanel
                  state={state}
                  enabled={canCommand}
                  onOrder={simulation.orderTransport}
                />
              ),
            },
            {
              id: "flight",
              label: "Vuelo",
              badge: state.flights.length || undefined,
              content: <FlightOrderPanel state={state} enabled={canCommand} onOrder={simulation.orderFlight} />,
            },
          ]}
        />
      </div>

      <div className="order-first flex min-w-0 flex-col gap-3 xl:order-none xl:min-h-0">
        <ResultBanner state={state} />
        {simulation.error && <Notice tone="error">{simulation.error}</Notice>}
        <Panel
          fill
          className="xl:flex-1"
          title="Simulación del enfrentamiento"
          action={
            <div className="flex flex-wrap items-center justify-end gap-3">
              <MatchCounters state={state} />
              <label className="flex shrink-0 items-center gap-2 text-xs text-slate-400">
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
          <GraphCanvas
            nodes={scene.nodes}
            links={scene.links}
            circles={scene.circles}
            selectedId={selectedSite ? towerNodeKey(selectedSite) : null}
            showLabels={showLabels}
            onSelect={selectOnPlane}
            extent={extent}
            heightClass="h-[28rem] xl:h-auto xl:min-h-[16rem] xl:flex-1"
          />
          <details className="mt-2 shrink-0 text-xs text-slate-400">
            <summary className="cursor-pointer select-none">Leyenda</summary>
            <GraphLegend items={scene.legend} />
          </details>
          <SimulationControls
            state={state}
            isPlaying={simulation.isPlaying}
            isBusy={simulation.isBusy}
            speed={simulation.speed}
            onSpeedChange={simulation.setSpeed}
            onTogglePlay={() => void simulation.togglePlay()}
            onStep={() => void simulation.step(1)}
            onReset={() => void simulation.reset()}
          />
        </Panel>
      </div>

      <aside className="flex min-w-0 flex-col gap-3 xl:min-h-0">
        <TabbedPanel<StatusTab>
          label="Estado"
          className="xl:flex-1"
          active={statusTab}
          onChange={setStatusTab}
          tabs={[
            {
              id: "convoy",
              label: `Oleada ${state.convoy.wave}`,
              badge: state.convoy.alive_count,
              content: <ConvoyPanel convoy={state.convoy} />,
            },
            {
              id: "towers",
              label: "Torres",
              badge: mannedTowers || undefined,
              content: (
                <TowerStatusPanel
                  towers={state.towers}
                  soldiers={state.soldiers}
                  attackingSoldiers={simulation.attackingSoldiers}
                />
              ),
            },
            {
              id: "bridges",
              label: "Puentes",
              badge: brokenBridges || undefined,
              content: <BridgePanel bridges={state.bridges} repairs={state.repairs} now={state.time} />,
            },
          ]}
        />
        <div className="xl:min-h-0 xl:flex-1">
          <EventLog entries={simulation.log} fill />
        </div>
      </aside>
    </div>
  );
}
