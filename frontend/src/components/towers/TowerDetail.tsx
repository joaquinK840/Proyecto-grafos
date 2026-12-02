import { RadioTower } from "lucide-react";
import { POSITION_STYLES } from "../../presentation/elevatedGraphView";
import { formatNumber, formatSeconds } from "../../presentation/formatters";
import type { VertexGE } from "../../types/graph";
import type { TowerPlan } from "../../types/towerPlan";
import { Panel } from "../ui/Panel";

interface TowerDetailProps {
  plan: TowerPlan;
  vertex: VertexGE | null;
  step: number;
}

/**
 * Details of the focused GE position in the tower planning.
 *
 * For a chosen tower it shows its data, the substituted score formula and
 * which watched corridors were new and which were already covered. For the
 * base and for candidates that were not chosen it explains why.
 *
 * @param props.plan Tower plan.
 * @param props.vertex Focused GE vertex, or null.
 * @param props.step Current step of the player.
 */
export function TowerDetail({ plan, vertex, step }: TowerDetailProps) {
  const tower = vertex ? plan.towers.find((item) => item.vertex_id === vertex.id) : undefined;
  const distance = vertex ? plan.tree.distances[vertex.id] : undefined;

  return (
    <Panel title="Detalle de la posición" description="Toca una torre, la base o un candidato en el plano.">
      {!vertex ? (
        <div className="flex min-h-32 flex-col items-center justify-center gap-3 text-center text-sm text-slate-400">
          <RadioTower size={26} className="text-fuchsia-300" />
          <p>Sin posición seleccionada</p>
        </div>
      ) : (
        <div className="space-y-4 text-sm">
          <div className="flex items-center justify-between gap-3 rounded-xl bg-slate-800/70 p-4">
            <p className="truncate text-2xl font-bold text-white">{vertex.id}</p>
            <span className={`tone-badge tone-${tower ? "tower-selected" : POSITION_STYLES[vertex.position_type].tone}`}>
              {tower ? `Torre #${tower.order}` : POSITION_STYLES[vertex.position_type].label}
            </span>
          </div>

          <dl className="grid grid-cols-3 gap-3">
            <Field label="R_V" value={vertex.surveillance_radius === null ? "—" : formatNumber(vertex.surveillance_radius)} />
            <Field label="Altura z" value={vertex.height === null ? "—" : formatNumber(vertex.height)} />
            <Field label="D_T(B, p)" value={distance === undefined ? "fuera de T_E" : formatSeconds(distance)} />
          </dl>

          {tower ? (
            <>
              <div className="rounded-xl border border-fuchsia-900/70 bg-fuchsia-950/20 p-3">
                <p className="text-xs uppercase tracking-wider text-fuchsia-300/80">Puntuación al elegirla</p>
                <p className="mt-1 text-fuchsia-100">
                  S = {formatNumber(tower.new_coverage_length)} / (1 + {formatNumber(tower.tree_distance)} /{" "}
                  {formatNumber(plan.reference_time)}) = <strong>{formatNumber(tower.score)}</strong>
                </p>
                {tower.order > step && (
                  <p className="mt-1 text-xs text-slate-400">Todavía no construida en este paso.</p>
                )}
              </div>
              <div>
                <p className="mb-2 text-xs uppercase tracking-wider text-slate-400">Corredores dentro de R_V</p>
                <div className="flex flex-wrap gap-2">
                  {tower.watched_corridor_ids.map((corridorId) => {
                    const isNew = tower.new_corridor_ids.includes(corridorId);
                    return (
                      <span key={corridorId} className={`chip ${isNew ? "is-new" : ""}`}>
                        {corridorId} {isNew ? "· nuevo" : "· ya vigilado"}
                      </span>
                    );
                  })}
                </div>
              </div>
            </>
          ) : (
            <p className="rounded-xl border border-slate-800 p-3 text-slate-300">
              {explainNotChosen(vertex, distance, plan)}
            </p>
          )}
        </div>
      )}
    </Panel>
  );
}

/**
 * Explain why a GE position is not a tower.
 *
 * @param vertex Focused vertex.
 * @param distance Its D_T, or undefined if it is outside the tree.
 * @param plan Tower plan.
 * @returns Explanation text.
 */
function explainNotChosen(vertex: VertexGE, distance: number | undefined, plan: TowerPlan): string {
  if (vertex.position_type === "base") {
    return "Base: raíz del árbol T_E, desde aquí se mide D_T. No es candidata a torre.";
  }
  if (vertex.position_type !== "tower_candidate") {
    return "Esta posición no es candidata a torre.";
  }
  if (distance === undefined) {
    return "Candidata fuera de la componente de la base: no puede seleccionarse.";
  }
  return plan.towers.length >= plan.tower_limit
    ? `No fue elegida: se alcanzó el límite K = ${plan.tower_limit} con candidatos de mayor puntuación.`
    : "No fue elegida: cuando terminó la selección ya no aportaba cobertura nueva.";
}

/**
 * Small label/value box.
 *
 * @param props.label Field name.
 * @param props.value Field value.
 */
function Field({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-slate-800 p-3">
      <dt className="text-xs text-slate-400">{label}</dt>
      <dd className="mt-1 font-semibold text-slate-100">{value}</dd>
    </div>
  );
}
