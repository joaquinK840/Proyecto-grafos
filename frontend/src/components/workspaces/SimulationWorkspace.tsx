import { useMemo, useState } from "react";
import { LoaderCircle } from "lucide-react";
import type { ScenarioGraphs } from "../../hooks/useScenarioGraphs";
import { useSimulation } from "../../hooks/useSimulation";
import { buildSimulationScene } from "../../presentation/simulationScene";
import type { ScenarioSummary } from "../../types/scenario";
import { GraphCanvas } from "../graph/GraphCanvas";
import { GraphLegend } from "../graph/GraphLegend";
import { BridgePanel } from "../simulation/BridgePanel";
import { ConvoyPanel } from "../simulation/ConvoyPanel";
import { EventLog } from "../simulation/EventLog";
import { FlightOrderPanel } from "../simulation/FlightOrderPanel";
import { RecruitPanel } from "../simulation/RecruitPanel";
import { ResultBanner } from "../simulation/ResultBanner";
import { SimulationControls } from "../simulation/SimulationControls";
import { TowerStatusPanel } from "../simulation/TowerStatusPanel";
import { TransportOrderPanel } from "../simulation/TransportOrderPanel";
import { EmptyState } from "../ui/EmptyState";
import { Notice } from "../ui/Notice";
import { Panel } from "../ui/Panel";

interface SimulationWorkspaceProps {
  graphs: ScenarioGraphs;
  summary: ScenarioSummary;
}

/**
 * Workspace of the confrontation driven by the logical clock (point 11).
 *
 * Two columns: the main one has the shared plane (towers, effective ranges,
 * the convoy moving along its route, the soldiers travelling over GE), the
 * playback controls, the purchase of soldiers, the ground transport orders
 * (point 7) and the chronological log; the side one keeps the convoy health
 * and the live status of the towers (troops, soldiers on their way, range
 * and recharge) and of the bridges (resistance and repairs, point 8), so
 * the user always sees who is attacking, how often, and what is broken.
 * Purchases and orders are allowed before and during the confrontation.
 *
 * @param props.graphs Data of both graphs.
 * @param props.summary Loaded scenario (a different one restarts the confrontation).
 */
export function SimulationWorkspace({ graphs, summary }: SimulationWorkspaceProps) {
  const simulation = useSimulation(summary);
  const [showLabels, setShowLabels] = useState(false);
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
            description="Torres del plan, convoy del JSON y reloj en t = 0."
            heightClass="h-[32rem]"
          />
        )}
      </Panel>
    );
  }

  const canCommand = state.status === "setup" || state.status === "running";

  return (
    <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_340px]">
      <div className="min-w-0 space-y-5">
        <ResultBanner state={state} />
        {simulation.error && <Notice tone="error">{simulation.error}</Notice>}

        <Panel
          title="Simulación del enfrentamiento"
          description="Reloj lógico en segundos: el convoy decide en cada intersección y las torres atacan en cada actualización de combate."
          action={
            <label className="flex shrink-0 items-center gap-2 text-xs text-slate-400">
              <input
                type="checkbox"
                checked={showLabels}
                onChange={(event) => setShowLabels(event.target.checked)}
                className="accent-indigo-500"
              />
              Etiquetas
            </label>
          }
        >
          <GraphCanvas
            nodes={scene.nodes}
            links={scene.links}
            circles={scene.circles}
            selectedId={null}
            showLabels={showLabels}
            onSelect={() => undefined}
            extent={extent}
            heightClass="h-[32rem]"
          />
          <GraphLegend items={scene.legend} />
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

        <div className="grid items-start gap-5 lg:grid-cols-2">
          <div className="min-w-0 space-y-5">
            <RecruitPanel
              budget={state.budget}
              rewards={state.rewards}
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
            <TransportOrderPanel
              state={state}
              positions={graphs.ge.vertices}
              enabled={canCommand}
              onOrder={simulation.orderTransport}
            />
            <FlightOrderPanel
              state={state}
              enabled={canCommand}
              onOrder={simulation.orderFlight}
            />
          </div>
          <EventLog entries={simulation.log} />
        </div>
      </div>

      <aside className="space-y-4">
        <ConvoyPanel convoy={state.convoy} />
        <TowerStatusPanel
          towers={state.towers}
          soldiers={state.soldiers}
          attackingSoldiers={simulation.attackingSoldiers}
        />
        <BridgePanel bridges={state.bridges} repairs={state.repairs} now={state.time} />
      </aside>
    </div>
  );
}
