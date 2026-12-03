import { Coins, HardHat, UserPlus } from "lucide-react";
import { formatNumber } from "../../presentation/formatters";
import { SOLDIER_OPTIONS } from "../../presentation/soldierCatalog";
import { SOLDIER_SPRITES } from "../../presentation/unitSprites";
import type { BudgetState, RepairSettings, SoldierType } from "../../types/simulation";
import { Panel } from "../ui/Panel";
import { UnitSprite } from "../ui/UnitSprite";

interface RecruitPanelProps {
  budget: BudgetState;
  /** Rewards earned so far (already added to the available budget). */
  rewards: number;
  baseId: string;
  /** Engineer cost, crew size and engineers waiting at the base. */
  repairs: RepairSettings;
  /** False once the confrontation ended. */
  enabled: boolean;
  onRecruit: (soldierType: SoldierType) => void;
  onRecruitEngineer: () => void;
}

/**
 * Purchase of soldiers and engineers with the budget (points 7, 8 and 10).
 *
 * Shows the available and reserved money, one row per specialty with its
 * sprite and cost, and the engineers that rebuild destroyed bridges
 * (automatic repairs need `crew_size` of them at the base). A purchase the
 * money cannot cover is disabled here and rejected by the backend anyway
 * (no balance can become negative). Everything bought appears at the base.
 *
 * @param props.budget Available and reserved money.
 * @param props.rewards Rewards earned by destroying machines.
 * @param props.baseId Base where the units appear.
 * @param props.repairs Engineer cost, crew size and engineers at the base.
 * @param props.enabled Whether purchases are still allowed.
 * @param props.onRecruit Buy one soldier of a specialty.
 * @param props.onRecruitEngineer Buy one engineer.
 */
export function RecruitPanel({
  budget,
  rewards,
  baseId,
  repairs,
  enabled,
  onRecruit,
  onRecruitEngineer,
}: RecruitPanelProps) {
  const engineerAffordable = budget.available >= repairs.engineer_cost;
  return (
    <Panel title="Comprar unidades" description={`Todo lo comprado aparece en la base ${baseId}.`}>
      <div className="mb-3 grid grid-cols-3 gap-2 text-center">
        <BudgetFigure label="Disponible" value={budget.available} highlight />
        <BudgetFigure label="Reservado" value={budget.reserved} />
        <BudgetFigure label="Recompensas" value={rewards} />
      </div>
      <ul className="space-y-2">
        {SOLDIER_OPTIONS.map((option) => {
          const affordable = budget.available >= option.cost;
          return (
            <li key={option.type} className="edge-row flex items-center justify-between gap-3">
              <span className="flex min-w-0 items-center gap-3">
                <UnitSprite src={SOLDIER_SPRITES[option.type]} alt={option.label} size="lg" />
                <span className="min-w-0">
                  <span className="block text-sm font-medium text-slate-100">{option.label}</span>
                  <span className="block text-[11px] text-slate-400">{option.summary}</span>
                </span>
              </span>
              <button
                type="button"
                className="button-primary shrink-0 gap-1.5 px-3 text-xs"
                onClick={() => onRecruit(option.type)}
                disabled={!enabled || !affordable}
                title={affordable ? undefined : "Presupuesto insuficiente"}
              >
                <UserPlus size={13} />
                {formatNumber(option.cost)}
              </button>
            </li>
          );
        })}
        <li className="edge-row flex items-center justify-between gap-3">
          <span className="flex min-w-0 items-center gap-3">
            <span className="flex h-14 w-14 flex-none items-center justify-center text-amber-300">
              <HardHat size={30} />
            </span>
            <span className="min-w-0">
              <span className="block text-sm font-medium text-slate-100">Ingeniero</span>
              <span className="block text-[11px] text-slate-400">
                Repara puentes · {repairs.crew_size} por reparación · en la base: {repairs.engineers_at_base}
              </span>
              {repairs.engineers_missing > 0 && (
                <span className="block text-[11px] font-medium text-amber-300">
                  Faltan {repairs.engineers_missing} para reparar el próximo puente
                </span>
              )}
            </span>
          </span>
          <button
            type="button"
            className="button-primary shrink-0 gap-1.5 px-3 text-xs"
            onClick={onRecruitEngineer}
            disabled={!enabled || !engineerAffordable}
            title={engineerAffordable ? undefined : "Presupuesto insuficiente"}
          >
            <UserPlus size={13} />
            {formatNumber(repairs.engineer_cost)}
          </button>
        </li>
      </ul>
    </Panel>
  );
}

/**
 * One amount of the budget summary.
 *
 * @param props.label Name of the amount.
 * @param props.value Money.
 * @param props.highlight Draw it as the main figure.
 */
function BudgetFigure({ label, value, highlight = false }: { label: string; value: number; highlight?: boolean }) {
  return (
    <div className="rounded-lg border border-slate-700/60 bg-slate-800/40 px-2 py-1.5">
      <p className="text-[10.5px] uppercase tracking-wide text-slate-400">{label}</p>
      <p className={`flex items-center justify-center gap-1 text-sm font-semibold tabular-nums ${highlight ? "text-amber-200" : "text-slate-200"}`}>
        {highlight && <Coins size={13} />}
        {formatNumber(value)}
      </p>
    </div>
  );
}
