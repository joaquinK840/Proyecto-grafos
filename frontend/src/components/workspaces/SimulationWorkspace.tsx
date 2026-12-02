import { useMemo, useState } from "react";
import { LoaderCircle } from "lucide-react";
import type { ScenarioGraphs } from "../../hooks/useScenarioGraphs";
import { useSimulation } from "../../hooks/useSimulation";
import { buildSimulationScene } from "../../presentation/simulationScene";
import type { ScenarioSummary } from "../../types/scenario";
import { GraphCanvas } from "../graph/GraphCanvas";
import { GraphLegend } from "../graph/GraphLegend";
import { ConvoyPanel } from "../simulation/ConvoyPanel";
import { EventLog } from "../simulation/EventLog";
import { ResultBanner } from "../simulation/ResultBanner";
import { SimulationControls } from "../simulation/SimulationControls";
import { SoldierPlacement } from "../simulation/SoldierPlacement";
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
 * Shows GE and GM on the shared plane with the towers, their soldiers and
 * effective ranges, the convoy moving along its route, the playback
 * controls, the provisional soldier placement, the health of every machine,
 * the log that explains each event and the final result.
 *
 * @param props.graphs Data of both graphs.
 * @param props.summary Loaded scenario (a new one restarts the confrontation).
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

  return (
    <div className="space-y-5">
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
        <div className="space-y-5">
          <SoldierPlacement
            towers={state.towers}
            enabled={state.status === "setup"}
            onPlace={(towerId, soldierType) => void simulation.placeSoldier(towerId, soldierType)}
            onRemove={(soldierId) => void simulation.removeSoldier(soldierId)}
          />
          <ConvoyPanel convoy={state.convoy} />
        </div>
        <EventLog entries={simulation.log} />
      </div>
    </div>
  );
}
