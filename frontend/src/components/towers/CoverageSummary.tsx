import { coverageAtStep } from "../../presentation/towerPlanView";
import { formatNumber, formatPercent } from "../../presentation/formatters";
import type { TowerPlan } from "../../types/towerPlan";
import { Panel } from "../ui/Panel";

interface CoverageSummaryProps {
  plan: TowerPlan;
  step: number;
}

/**
 * Coverage reached at the current step of the player.
 *
 * @param props.plan Tower plan.
 * @param props.step Number of towers shown as built.
 */
export function CoverageSummary({ plan, step }: CoverageSummaryProps) {
  const coverage = coverageAtStep(plan, step);
  const uncovered = plan.covered_corridor_ids
    .concat(plan.uncovered_corridor_ids)
    .filter((corridorId) => !coverage.coveredIds.has(corridorId));

  return (
    <Panel title="Cobertura" description="Longitud de corredores de GM vigilada en este paso.">
      <div className="space-y-4">
        <div>
          <div className="flex items-baseline justify-between">
            <span className="text-3xl font-bold text-cyan-200">{formatPercent(coverage.ratio)}</span>
            <span className="text-xs text-slate-400">
              {formatNumber(coverage.coveredLength)} / {formatNumber(plan.total_length)}
            </span>
          </div>
          <div className="coverage-bar mt-2" role="progressbar" aria-valuenow={Math.round(coverage.ratio * 100)} aria-valuemin={0} aria-valuemax={100}>
            <span style={{ width: `${coverage.ratio * 100}%` }} />
          </div>
        </div>

        <dl className="grid grid-cols-3 gap-3 text-sm">
          <div className="rounded-xl border border-slate-800 p-3">
            <dt className="text-xs text-slate-400">Torres</dt>
            <dd className="mt-1 font-semibold text-slate-100">
              {Math.min(step, plan.towers.length)} / K {plan.tower_limit}
            </dd>
          </div>
          <div className="rounded-xl border border-slate-800 p-3">
            <dt className="text-xs text-slate-400">D₀</dt>
            <dd className="mt-1 font-semibold text-slate-100">{formatNumber(plan.reference_time)}</dd>
          </div>
          <div className="rounded-xl border border-slate-800 p-3">
            <dt className="text-xs text-slate-400">Vigilados</dt>
            <dd className="mt-1 font-semibold text-slate-100">{coverage.coveredIds.size}</dd>
          </div>
        </dl>

        <div>
          <p className="mb-2 text-xs uppercase tracking-wider text-slate-400">Sin vigilancia</p>
          {uncovered.length ? (
            <div className="flex flex-wrap gap-2">
              {uncovered.map((corridorId) => (
                <span key={corridorId} className="chip is-warning">
                  {corridorId}
                </span>
              ))}
            </div>
          ) : (
            <p className="text-sm text-cyan-200">Todos los corredores están vigilados.</p>
          )}
        </div>
      </div>
    </Panel>
  );
}
