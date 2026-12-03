import { Crosshair, Truck } from "lucide-react";
import { formatNumber, formatSeconds } from "../../presentation/formatters";
import { formatSoldierName } from "../../presentation/soldierCatalog";
import { SOLDIER_SPRITES } from "../../presentation/unitSprites";
import type { RosterSoldier, SoldierState, TowerState } from "../../types/simulation";
import { Panel } from "../ui/Panel";
import { UnitSprite } from "../ui/UnitSprite";

interface TowerStatusPanelProps {
  towers: TowerState[];
  soldiers: RosterSoldier[];
  /** Soldiers that fired during the last advance. */
  attackingSoldiers: string[];
}

/**
 * Live status of the towers: who is inside, who can reach the convoy and
 * how long each soldier still needs before firing again.
 *
 * The recharge bar fills during the cooldown (1 / attack frequency) and is
 * full when the soldier is ready; the soldier that has just fired is
 * highlighted. With this the user sees at a glance what is attacking the
 * convoy and how often. Soldiers still on their way are listed as
 * reservations ("en camino"): they hold a place but do not attack yet.
 *
 * @param props.towers Built towers with their soldiers.
 * @param props.attackingSoldiers Soldiers that attacked in the last advance.
 */
export function TowerStatusPanel({ towers, soldiers, attackingSoldiers }: TowerStatusPanelProps) {
  const firing = new Set(attackingSoldiers);
  const soldierNames = new Map(
    soldiers.map((soldier) => [
      soldier.id,
      formatSoldierName(soldier.type, soldier.id),
    ]),
  );
  const manned = towers.filter((tower) => tower.soldiers.length > 0 || tower.reservations.length > 0);
  const empty = towers.filter((tower) => tower.soldiers.length === 0 && tower.reservations.length === 0);

  return (
    <Panel title="Torres activas" description="Tropas, alcance y recarga hasta el próximo disparo.">
      {manned.length ? (
        <div className="space-y-4">
          {manned.map((tower) => (
            <section key={tower.id}>
              <p className="mb-2 text-sm font-semibold text-slate-100">
                {tower.id} <span className="text-xs font-normal text-slate-400">· z {formatNumber(tower.height)}</span>
              </p>
              <ul className="space-y-2">
                {tower.soldiers.map((soldier) => (
                  <SoldierRow
                    key={soldier.id}
                    soldier={soldier}
                    justFired={firing.has(soldier.id)}
                  />
                ))}
              </ul>
              {tower.reservations.length > 0 && (
                <p className="mt-2 flex items-center gap-1.5 text-[11px] text-amber-200/90">
                  <Truck size={12} />
                  En camino (lugar reservado):{" "}
                  {tower.reservations.map((id) => soldierNames.get(id) ?? id).join(", ")}
                </p>
              )}
            </section>
          ))}
        </div>
      ) : (
        <p className="text-sm text-slate-400">Ninguna torre tiene tropas todavía.</p>
      )}
      {empty.length > 0 && (
        <p className="mt-3 text-xs text-slate-500">Sin tropas: {empty.map((tower) => tower.id).join(", ")}</p>
      )}
    </Panel>
  );
}

/**
 * One soldier: sprite, specialty, cadence, range state and recharge bar.
 *
 * @param props.soldier Soldier state.
 * @param props.justFired Whether it attacked in the last advance.
 */
function SoldierRow({ soldier, justFired }: { soldier: SoldierState; justFired: boolean }) {
  const ready = soldier.ready_in <= 0;
  const charge = ready ? 1 : 1 - soldier.ready_in / soldier.attack_period;

  return (
    <li className={`soldier-status ${justFired ? "is-firing" : ""}`}>
      <div className="flex items-center justify-between gap-2 text-xs">
        <span className="flex min-w-0 items-center gap-2 font-medium text-slate-100">
          <UnitSprite src={SOLDIER_SPRITES[soldier.type]} alt="" size="md" />
          <span>
            {justFired && <Crosshair size={12} className="mr-1 inline text-fuchsia-300" />}
            {formatSoldierName(soldier.type, soldier.id)}
          </span>
        </span>
        <span className={`range-chip ${soldier.in_range ? "is-in" : ""}`}>
          {soldier.in_range ? "en alcance" : "fuera de alcance"}
        </span>
      </div>
      <p className="mt-0.5 text-[11px] text-slate-400">
        {formatNumber(soldier.damage)} de daño · 1 ataque cada {formatSeconds(soldier.attack_period)} · R_ef{" "}
        {formatNumber(soldier.effective_range)}
      </p>
      <div className="mt-1 flex items-center gap-2">
        <span className="cooldown-bar">
          <span className={ready ? "is-ready" : ""} style={{ width: `${charge * 100}%` }} />
        </span>
        <span className="w-20 shrink-0 text-right text-[11px] tabular-nums text-slate-300">
          {ready ? "listo" : `faltan ${formatSeconds(soldier.ready_in)}`}
        </span>
      </div>
    </li>
  );
}
