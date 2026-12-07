import { Coins } from "lucide-react";
import { formatNumber } from "../../presentation/formatters";
import type { BudgetState } from "../../types/simulation";

interface BudgetSummaryProps {
  budget: BudgetState;
  /** Rewards earned so far (already added to the available budget). */
  rewards: number;
}

/**
 * Money of the resistance (point 10), always visible above the order tabs:
 * available, reserved by authorized flights, and rewards earned.
 *
 * @param props.budget Available and reserved money.
 * @param props.rewards Rewards earned by destroying machines.
 */
export function BudgetSummary({ budget, rewards }: BudgetSummaryProps) {
  return (
    <div className="panel grid shrink-0 grid-cols-3 gap-2 p-2.5 text-center">
      <BudgetFigure label="Disponible" value={budget.available} highlight />
      <BudgetFigure label="Reservado" value={budget.reserved} />
      <BudgetFigure label="Recompensas" value={rewards} />
    </div>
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
