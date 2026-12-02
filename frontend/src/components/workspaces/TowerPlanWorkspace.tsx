import { useEffect, useMemo, useState } from "react";
import { LoaderCircle } from "lucide-react";
import type { ScenarioGraphs } from "../../hooks/useScenarioGraphs";
import { useTowerPlan } from "../../hooks/useTowerPlan";
import { buildTowerScene, parseTowerNodeKey, towerNodeKey } from "../../presentation/towerPlanView";
import { explainStep } from "../../presentation/towerStepExplanation";
import type { ScenarioSummary } from "../../types/scenario";
import { GraphCanvas } from "../graph/GraphCanvas";
import { GraphLegend } from "../graph/GraphLegend";
import { CoverageSummary } from "../towers/CoverageSummary";
import { TowerDetail } from "../towers/TowerDetail";
import { TowerList } from "../towers/TowerList";
import { TowerStepControl } from "../towers/TowerStepControl";
import { EmptyState } from "../ui/EmptyState";
import { Notice } from "../ui/Notice";
import { Panel } from "../ui/Panel";

const PLAY_INTERVAL_MS = 1300;

interface TowerPlanWorkspaceProps {
  graphs: ScenarioGraphs;
  summary: ScenarioSummary;
}

/**
 * Workspace of the tower planning (point 4).
 *
 * Draws GE and GM together (they share the plane): the base, the chosen
 * towers numbered in choice order with their surveillance radius, and the
 * GM corridors colored as watched or not. A player walks through the
 * iterative selection step by step, explaining each choice, and selecting
 * a position focuses the corridors it watches.
 *
 * @param props.graphs Data of both graphs.
 * @param props.summary Scenario summary (a new one reloads the plan).
 */
export function TowerPlanWorkspace({ graphs, summary }: TowerPlanWorkspaceProps) {
  const { plan, isLoading, error } = useTowerPlan(summary, true);
  const total = plan?.towers.length ?? 0;
  const [stepState, setStepState] = useState<number | null>(null);
  const step = Math.min(stepState ?? total, total);
  const [isPlaying, setIsPlaying] = useState(false);
  const [focusId, setFocusId] = useState<string | null>(null);
  const [showRadii, setShowRadii] = useState(true);
  const [showElevatedEdges, setShowElevatedEdges] = useState(true);
  const [showLabels, setShowLabels] = useState(true);

  useEffect(() => {
    if (!isPlaying) return;
    const timer = window.setInterval(() => {
      setStepState((current) => Math.min((current ?? total) + 1, total));
    }, PLAY_INTERVAL_MS);
    return () => window.clearInterval(timer);
  }, [isPlaying, total]);

  useEffect(() => {
    if (isPlaying && step >= total) setIsPlaying(false);
  }, [isPlaying, step, total]);

  const scene = useMemo(
    () =>
      plan
        ? buildTowerScene(graphs.ge, graphs.gm, plan, { step, focusId, showRadii, showElevatedEdges })
        : null,
    [plan, graphs, step, focusId, showRadii, showElevatedEdges],
  );
  const extent = useMemo(() => [...graphs.ge.vertices, ...graphs.gm.vertices], [graphs]);
  const focusedVertex = graphs.ge.vertices.find((vertex) => vertex.id === focusId) ?? null;

  /**
   * Start the playback (from the beginning if it is at the end) or pause it.
   */
  function togglePlay() {
    if (isPlaying) {
      setIsPlaying(false);
      return;
    }
    if (step >= total) setStepState(0);
    setIsPlaying(true);
  }

  /**
   * Focus a GE position from the canvas, or clear it when clicked again.
   *
   * @param nodeKey Key of the clicked node (GM nodes are ignored).
   */
  function selectNode(nodeKey: string) {
    const vertexId = parseTowerNodeKey(nodeKey);
    if (vertexId) setFocusId((current) => (current === vertexId ? null : vertexId));
  }

  /**
   * Manual step change; it stops the playback.
   *
   * @param next New step.
   */
  function changeStep(next: number) {
    setIsPlaying(false);
    setStepState(next);
  }

  return (
    <div className="space-y-5">
      <Panel
        title="Planificación de torres"
        description="GE y GM comparten el plano: cada torre vigila los corredores de GM cuyo punto medio cae dentro de su radio R_V."
        action={
          <div className="flex shrink-0 flex-wrap items-center justify-end gap-3 text-xs text-slate-400">
            <Toggle label="Radios" checked={showRadii} onChange={setShowRadii} />
            <Toggle label="Caminos GE" checked={showElevatedEdges} onChange={setShowElevatedEdges} />
            <Toggle label="Etiquetas" checked={showLabels} onChange={setShowLabels} />
          </div>
        }
      >
        {error && <Notice tone="error">{error}</Notice>}
        {scene && plan ? (
          <>
            <GraphCanvas
              nodes={scene.nodes}
              links={scene.links}
              circles={scene.circles}
              selectedId={focusId ? towerNodeKey(focusId) : null}
              showLabels={showLabels}
              onSelect={selectNode}
              extent={extent}
              heightClass="h-[32rem]"
            />
            <GraphLegend items={scene.legend} />
            <TowerStepControl
              step={step}
              total={total}
              isPlaying={isPlaying}
              explanation={explainStep(plan, step)}
              onStepChange={changeStep}
              onTogglePlay={togglePlay}
            />
          </>
        ) : (
          !error && (
            <EmptyState
              icon={<LoaderCircle size={30} className={isLoading ? "animate-spin" : ""} />}
              title={isLoading ? "Planificando torres…" : "Sin planificación"}
              description="Árbol T_E con tiempo a pie y selección iterativa por S(p)."
              heightClass="h-[32rem]"
            />
          )
        )}
      </Panel>

      {plan && (
        <div className="grid items-start gap-5 lg:grid-cols-2">
          <TowerList towers={plan.towers} step={step} focusId={focusId} onFocus={(id) => setFocusId(id)} />
          <div className="space-y-5">
            <CoverageSummary plan={plan} step={step} />
            <TowerDetail plan={plan} vertex={focusedVertex} step={step} />
          </div>
        </div>
      )}
    </div>
  );
}

/**
 * Small labeled checkbox for the panel toolbar.
 *
 * @param props.label Text next to the checkbox.
 * @param props.checked Current value.
 * @param props.onChange Called with the new value.
 */
function Toggle({
  label,
  checked,
  onChange,
}: {
  label: string;
  checked: boolean;
  onChange: (value: boolean) => void;
}) {
  return (
    <label className="flex items-center gap-2">
      <input
        type="checkbox"
        checked={checked}
        onChange={(event) => onChange(event.target.checked)}
        className="accent-fuchsia-500"
      />
      {label}
    </label>
  );
}
