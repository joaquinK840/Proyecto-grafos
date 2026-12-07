import { formatNumber, formatSeconds, formatRoute } from "../../presentation/formatters";
import { ENEMY_SPRITES } from "../../presentation/unitSprites";
import type { ConvoyState, WaveComposition } from "../../types/simulation";
import { Panel } from "../ui/Panel";
import { UnitSprite } from "../ui/UnitSprite";

const UNIT_LABELS = { tank: "Tanque", truck: "Camión", robot: "Robot" } as const;

interface ConvoyPanelProps {
  convoy: ConvoyState;
}

/**
 * Text of a wave composition.
 *
 * @param wave Machines by type.
 * @returns For example "10 robots, 2 camiones" (types with 0 are skipped).
 */
function describeWave(wave: WaveComposition): string {
  const parts = [
    [wave.robot, "robot", "robots"],
    [wave.truck, "camión", "camiones"],
    [wave.tank, "tanque", "tanques"],
  ] as const;
  return parts
    .filter(([count]) => count > 0)
    .map(([count, one, many]) => `${count} ${count === 1 ? one : many}`)
    .join(", ");
}

/**
 * State of the current wave: its number, where it is, the health of each
 * machine, each one with its pixel art sprite (grayed out once destroyed),
 * and what the next wave will bring when this one is destroyed.
 *
 * @param props.convoy Convoy state returned by the API.
 */
export function ConvoyPanel({ convoy }: ConvoyPanelProps) {
  const where =
    convoy.status === "in_corridor"
      ? `Cruzando ${convoy.corridor_id} desde ${convoy.current_vertex} (llega en t = ${formatSeconds(convoy.arrival_time)})`
      : `En ${convoy.current_vertex}`;

  return (
    <Panel
      title={`Convoy · oleada ${convoy.wave}`}
      description={`${convoy.alive_count} de ${convoy.units.length} máquinas vivas.`}
    >
      <div className="space-y-3">
        <p className="text-sm text-slate-300">{where}</p>
        <p className="text-xs text-slate-400">
          Siguiente oleada ({convoy.wave + 1}): {describeWave(convoy.next_wave)}. Sale en cuanto esta sea destruida.
        </p>
        <p className="text-xs text-slate-400">Recorrido: {formatRoute(convoy.visited)}</p>
        <ul className="space-y-2">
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
