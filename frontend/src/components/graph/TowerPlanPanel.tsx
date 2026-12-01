import { formatNumber, formatSeconds } from "../../presentation/formatters";
import type { TowerPlan } from "../../types/towerPlan";

interface TowerPlanPanelProps {
  plan: TowerPlan | null;
  isLoading: boolean;
}

/** Compact summary of the MST, selected towers, and maze coverage. */
export function TowerPlanPanel({ plan, isLoading }: TowerPlanPanelProps) {
  if (isLoading) {
    return <p className="text-sm text-slate-400">Calculando árbol y cobertura…</p>;
  }
  if (!plan) {
    return <p className="text-sm text-slate-400">Carga un escenario para calcular el plan.</p>;
  }

  return (
    <div className="space-y-4 text-sm">
      <div>
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
          Árbol de expansión mínima
        </p>
        <p className="mt-1 text-slate-200">
          {plan.tree_vertex_ids.length} posiciones · {plan.tree_edge_ids.length} conexiones
        </p>
        <p className="mt-1 break-words text-xs text-slate-400">
          Acceso desde la base:{" "}
          {Object.entries(plan.access_times)
            .map(([id, seconds]) => `${id} ${formatSeconds(seconds)}`)
            .join(" · ") || "sin posiciones accesibles a pie"}
        </p>
      </div>

      <div>
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
          Torres seleccionadas
        </p>
        {plan.selected_towers.length ? (
          <ul className="mt-2 space-y-2">
            {plan.selected_towers.map((tower, index) => (
              <li
                key={tower.vertex_id}
                className="rounded-lg border border-slate-800 bg-slate-950/50 px-3 py-2"
              >
                <div className="flex items-center justify-between gap-3">
                  <span className="font-medium text-indigo-200">
                    {index + 1}. {tower.vertex_id}
                  </span>
                  <span className="text-xs text-slate-400">
                    puntaje {formatNumber(tower.score)}
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-400">
                  {tower.newly_covered_corridor_ids.join(", ")} · acceso{" "}
                  {formatSeconds(tower.access_time)}
                </p>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-2 text-slate-400">
            Ningún candidato accesible añade cobertura.
          </p>
        )}
      </div>

      <div className="border-t border-slate-800 pt-3">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
          Corredores vigilados
        </p>
        <p className="mt-1 text-slate-200">
          {plan.covered_corridor_ids.length
            ? plan.covered_corridor_ids.join(", ")
            : "Ninguno"}
        </p>
        <p className="mt-1 text-xs text-slate-400">
          Longitud cubierta: {formatNumber(plan.covered_total_length)}
        </p>
      </div>
    </div>
  );
}
