import { formatNumber, formatSeconds } from "../../presentation/formatters";
import { ENEMY_SPRITES } from "../../presentation/unitSprites";
import type { ConvoyState } from "../../types/simulation";
import { Panel } from "../ui/Panel";
import { UnitSprite } from "../ui/UnitSprite";

const UNIT_LABELS = { tank: "Tanque", truck: "Camión", robot: "Robot" } as const;

interface ConvoyPanelProps {
  convoy: ConvoyState;
}

/**
 * State of the enemy formation: where it is and the health of each machine,
 * each one with its pixel art sprite (grayed out once destroyed).
 *
 * @param props.convoy Convoy state returned by the API.
 */
export function ConvoyPanel({ convoy }: ConvoyPanelProps) {
  const where =
    convoy.status === "in_corridor"
      ? `Cruzando ${convoy.corridor_id} desde ${convoy.current_vertex} (llega en t = ${formatSeconds(convoy.arrival_time)})`
      : `En ${convoy.current_vertex}`;

  return (
    <Panel title="Convoy" description={`${convoy.alive_count} de ${convoy.units.length} máquinas vivas.`}>
      <div className="space-y-3">
        <p className="text-sm text-slate-300">{where}</p>
        <p className="text-xs text-slate-400">Recorrido: {convoy.visited.join(" → ")}</p>
        <ul className="max-h-72 space-y-2 overflow-y-auto pr-1">
          {convoy.units.map((unit) => {
            const ratio = unit.resistance / unit.max_resistance;
            return (
              <li key={unit.id} className={`flex items-center gap-2.5 ${unit.alive ? "" : "opacity-45"}`}>
                <UnitSprite src={ENEMY_SPRITES[unit.type]} alt={UNIT_LABELS[unit.type]} muted={!unit.alive} />
                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-slate-200">
                      {unit.id} <span className="text-slate-400">· {UNIT_LABELS[unit.type]}</span>
                    </span>
                    <span className="tabular-nums text-slate-400">
                      {unit.alive
                        ? `${formatNumber(unit.resistance)} / ${unit.max_resistance} HP`
                        : `destruida (+${unit.reward})`}
                    </span>
                  </div>
                  <span className="hp-bar mt-1">
                    <span
                      className={ratio > 0.5 ? "is-high" : ratio > 0.25 ? "is-mid" : "is-low"}
                      style={{ width: `${ratio * 100}%` }}
                    />
                  </span>
                </div>
              </li>
            );
          })}
        </ul>
      </div>
    </Panel>
  );
}
