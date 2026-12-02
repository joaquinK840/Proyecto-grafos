import type { TowerPlan } from "../types/towerPlan";
import { formatNumber, formatSeconds } from "./formatters";

/** Text that explains one step of the tower selection. */
export interface StepExplanation {
  title: string;
  body: string;
}

/**
 * Explain what happened at a step of the iterative tower selection.
 *
 * The project statement requires the interface to explain which operation
 * happened and why; this turns the plan data into that explanation.
 *
 * @param plan Tower plan returned by the API.
 * @param step Number of towers built so far (0 = none).
 * @returns Title and body of the explanation.
 */
export function explainStep(plan: TowerPlan, step: number): StepExplanation {
  if (step === 0) {
    return {
      title: "Paso 0 · sin torres",
      body:
        `Se evaluarán los candidatos dentro del árbol T_E. En cada paso se elige el de mayor ` +
        `S(p) = C(p) / (1 + D_T(B, p) / D₀), con D₀ = ${formatNumber(plan.reference_time)}.`,
    };
  }

  const tower = plan.towers[step - 1];
  const corridors = tower.new_corridor_ids.join(", ");
  const body =
    `S = ${formatNumber(tower.new_coverage_length)} / (1 + ${formatNumber(tower.tree_distance)} / ` +
    `${formatNumber(plan.reference_time)}) = ${formatNumber(tower.score)}. ` +
    `Es la mayor puntuación entre los candidatos con cobertura pendiente; vigila por primera vez ` +
    `${tower.new_corridor_ids.length} corredor(es): ${corridors}. ` +
    `D_T(B, ${tower.vertex_id}) = ${formatSeconds(tower.tree_distance)}.`;

  const isLast = step === plan.towers.length;
  const ending = !isLast
    ? ""
    : plan.towers.length >= plan.tower_limit
      ? ` Se alcanzó el límite K = ${plan.tower_limit}.`
      : ` Fin: ${plan.towers.length} de K = ${plan.tower_limit} torres, ningún otro candidato aporta cobertura nueva.`;

  return {
    title: `Paso ${step} · se elige ${tower.vertex_id}`,
    body: body + ending,
  };
}
