import { Castle, Lightbulb } from "lucide-react";
import { formatNumber } from "../../presentation/formatters";
import type { VertexGE } from "../../types/graph";
import type { SimulationState } from "../../types/simulation";
import { Panel } from "../ui/Panel";

interface TowerBuildPanelProps {
  state: SimulationState;
  /** GE positions (the tower candidates are taken from here). */
  positions: VertexGE[];
  /** Candidate chosen on the plane (or in the suggestion list); null if none. */
  selectedId: string | null;
  /** False once the confrontation ended. */
  enabled: boolean;
  /** Choose a candidate (same as clicking it on the plane). */
  onSelect: (vertexId: string) => void;
  /** Build and pay the tower. */
  onBuild: (vertexId: string) => void;
}

/**
 * Why the chosen position cannot get a tower now.
 *
 * @param state Current confrontation (towers, limit, price and budget).
 * @param vertex Chosen GE position.
 * @param enabled Whether orders are still allowed.
 * @returns The reason in Spanish, or null when the tower can be built. The
 *   backend runs the same checks and answers 409 if something changed.
 */
function blockingReason(state: SimulationState, vertex: VertexGE, enabled: boolean): string | null {
  const { cost, limit } = state.tower_settings;
  if (!enabled) return "La confrontación ya terminó.";
  if (vertex.position_type !== "tower_candidate") return `${vertex.id} no es candidata a torre.`;
  if (state.towers.some((tower) => tower.id === vertex.id)) return `Ya hay una torre en ${vertex.id}.`;
  if (state.towers.length >= limit) return `Se alcanzó el límite de ${limit} torres.`;
  if (state.budget.available < cost) {
    return `Presupuesto insuficiente: la torre cuesta ${formatNumber(cost)} y hay ${formatNumber(state.budget.available)}.`;
  }
  return null;
}

/**
 * Construction of towers chosen by the player.
 *
 * The player clicks a tower candidate on the plane (or a suggestion of the
 * list) and pays ``tower_cost`` to build it, before or during the
 * confrontation, up to K = ``tower_limit`` towers. The plan of point 4 only
 * suggests positions (dashed ring on the plane). A new tower counts from the
 * next combat update and the next decision of the convoy.
 *
 * @param props.state Current confrontation.
 * @param props.positions GE vertices.
 * @param props.selectedId Chosen candidate.
 * @param props.enabled Whether orders are still allowed.
 * @param props.onSelect Choose a candidate.
 * @param props.onBuild Build the chosen tower.
 */
export function TowerBuildPanel({ state, positions, selectedId, enabled, onSelect, onBuild }: TowerBuildPanelProps) {
  const { cost, limit } = state.tower_settings;
  const built = new Set(state.towers.map((tower) => tower.id));
  const selected = positions.find((position) => position.id === selectedId) ?? null;
  const reason = selected ? blockingReason(state, selected, enabled) : null;
  const pendingSuggestions = state.suggested_tower_ids.filter((id) => !built.has(id));

  return (
    <Panel
      title="Construir torres"
      description={`Haz clic en un candidato del plano. Cada torre cuesta ${formatNumber(cost)}; ${state.towers.length} de ${limit} construidas.`}
    >
      <div className="space-y-3">
        {selected ? (
          <div className="edge-row space-y-1.5">
            <p className="text-sm font-medium text-slate-100">
              {selected.id}
              {state.suggested_tower_ids.includes(selected.id) && (
                <span className="ml-2 text-xs text-amber-300">sugeridas</span>
              )}
            </p>
            {selected.position_type === "tower_candidate" && (
              <p className="text-xs text-slate-400">
                R_V {formatNumber(Number(selected.surveillance_radius))} · altura {formatNumber(Number(selected.height))}
              </p>
            )}
            {reason && <p className="text-xs text-amber-200">{reason}</p>}
            <button
              type="button"
              className="button-primary w-full gap-2 text-sm"
              onClick={() => onBuild(selected.id)}
              disabled={reason !== null}
            >
              <Castle size={14} />
              Construir torre ({formatNumber(cost)})
            </button>
          </div>
        ) : (
          <p className="text-sm text-slate-400">Ningún candidato seleccionado.</p>
        )}

        {pendingSuggestions.length > 0 && (
          <div>
            <p className="mb-1.5 flex items-center gap-1.5 text-xs text-slate-400">
              <Lightbulb size={13} className="text-amber-300" />
              Sugerencias de construcción:
            </p>
            <div className="flex flex-wrap gap-1.5">
              {pendingSuggestions.map((id) => (
                <button
                  key={id}
                  type="button"
                  className={`rounded-md border px-2 py-0.5 text-xs ${
                    id === selectedId
                      ? "border-amber-300 bg-amber-950/40 text-amber-100"
                      : "border-dashed border-amber-400/50 text-amber-200 hover:bg-amber-950/30"
                  }`}
                  onClick={() => onSelect(id)}
                  disabled={!enabled}
                >
                  {id}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </Panel>
  );
}
