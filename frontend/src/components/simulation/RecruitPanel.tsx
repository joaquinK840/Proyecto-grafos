import { UserPlus } from "lucide-react";
import { formatNumber } from "../../presentation/formatters";
import { SOLDIER_OPTIONS } from "../../presentation/soldierCatalog";
import { ENGINEER_SPRITE, HELICOPTER_SPRITE, SOLDIER_SPRITES } from "../../presentation/unitSprites";
import type {
  BudgetState,
  HelicopterSettingsState,
  RepairSettings,
  SoldierPurchaseCostsState,
  SoldierType,
} from "../../types/simulation";
import { Panel } from "../ui/Panel";
import { UnitSprite } from "../ui/UnitSprite";

interface RecruitPanelProps {
  budget: BudgetState;
  baseId: string;
  /** Engineer cost, crew size and engineers waiting at the base. */
  repairs: RepairSettings;
  soldierPurchaseCosts: SoldierPurchaseCostsState;
  helicopterCount: number;
  helicopterSettings: HelicopterSettingsState;
  /** False once the confrontation ended. */
  enabled: boolean;
  onRecruit: (soldierType: SoldierType) => void;
  onRecruitEngineer: () => void;
  onRecruitHelicopter: () => void;
}

/**
 * Purchase of soldiers, engineers and helicopters with the scenario budget.
 *
 * Shows one row per specialty with its sprite and cost (the money itself is
 * in ``BudgetSummary``), and the engineers that rebuild destroyed bridges
 * (automatic repairs need `crew_size` of them at the base). A purchase the
 * money cannot cover is disabled here and rejected by the backend anyway
 * (no balance can become negative). Everything bought appears at the base.
 *
 * @param props.budget Available money (to disable what it cannot pay).
 * @param props.baseId Base where the units appear.
 * @param props.repairs Engineer cost, crew size and engineers at the base.
 * @param props.soldierPurchaseCosts Prices of the soldier specialties.
 * @param props.helicopterCount Number of helicopters already purchased.
 * @param props.helicopterSettings Fleet and flight settings from the scenario.
 * @param props.enabled Whether purchases are still allowed.
 * @param props.onRecruit Buy one soldier of a specialty.
 * @param props.onRecruitEngineer Buy one engineer.
 * @param props.onRecruitHelicopter Buy one helicopter.
 */
export function RecruitPanel({
  budget,
  baseId,
  repairs,
  soldierPurchaseCosts,
  helicopterCount,
  helicopterSettings,
  enabled,
  onRecruit,
  onRecruitEngineer,
  onRecruitHelicopter,
}: RecruitPanelProps) {
  const engineerAffordable = budget.available >= repairs.engineer_cost;
  const helicopterAffordable = budget.available >= helicopterSettings.purchase_cost;
  const helicopterLimitReached = helicopterCount >= helicopterSettings.max_count;
  return (
    <Panel title="Comprar unidades" description={`Todo lo comprado aparece en la base ${baseId}.`}>
      <ul className="space-y-2">
        {SOLDIER_OPTIONS.map((option) => {
          const cost = soldierPurchaseCosts[option.type];
          const affordable = budget.available >= cost;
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
                {formatNumber(cost)}
              </button>
            </li>
          );
        })}
        <li className="edge-row flex items-center justify-between gap-3">
          <span className="flex min-w-0 items-center gap-3">
            <UnitSprite src={ENGINEER_SPRITE} alt="Ingeniero" size="lg" />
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
        <li className="edge-row flex items-center justify-between gap-3">
          <span className="flex min-w-0 items-center gap-3">
            <UnitSprite src={HELICOPTER_SPRITE} alt="Helicóptero" size="lg" />
            <span className="min-w-0">
              <span className="block text-sm font-medium text-slate-100">Helicóptero</span>
              <span className="block text-[11px] text-slate-400">
                En la base: {helicopterCount}/{helicopterSettings.max_count} · {helicopterSettings.max_uses} usos ·
                vuelo {formatNumber(helicopterSettings.flight_cost)}
              </span>
            </span>
          </span>
          <button
            type="button"
            className="button-primary shrink-0 gap-1.5 px-3 text-xs"
            onClick={onRecruitHelicopter}
            disabled={!enabled || !helicopterAffordable || helicopterLimitReached}
            title={
              helicopterLimitReached
                ? "Límite de helicópteros alcanzado"
                : helicopterAffordable ? undefined : "Presupuesto insuficiente"
            }
          >
            <UserPlus size={13} />
            {formatNumber(helicopterSettings.purchase_cost)}
          </button>
        </li>
      </ul>
    </Panel>
  );
}

