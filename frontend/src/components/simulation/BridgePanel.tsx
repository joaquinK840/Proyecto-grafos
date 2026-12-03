import { Construction, HardHat } from "lucide-react";
import { formatSeconds } from "../../presentation/formatters";
import type { BridgeState, RepairSettings } from "../../types/simulation";
import { Panel } from "../ui/Panel";

interface BridgePanelProps {
  bridges: BridgeState[];
  repairs: RepairSettings;
  /** Current logical time, for the countdowns. */
  now: number;
}

/**
 * Live state of the GE bridges (point 8).
 *
 * Every bridge shows its resistance (each motorcycle that finishes crossing
 * takes one point) and, once destroyed, where its repair stands: its place
 * in the queue (and how many engineers are missing), the crew on its way,
 * the reconstruction countdown, or the crew walking back to the base.
 *
 * @param props.bridges Bridges of the confrontation.
 * @param props.repairs Reconstruction rules and missing engineers.
 * @param props.now Current logical time.
 */
export function BridgePanel({ bridges, repairs, now }: BridgePanelProps) {
  return (
    <Panel
      title="Puentes"
      description={`Cada moto que termina de cruzar resta 1. Reparar: ${repairs.crew_size} ingenieros · ${formatSeconds(repairs.rebuild_time)}.`}
    >
      {bridges.length ? (
        <ul className="space-y-2">
          {bridges.map((bridge) => (
            <BridgeRow key={bridge.id} bridge={bridge} repairs={repairs} now={now} />
          ))}
        </ul>
      ) : (
        <p className="text-sm text-slate-400">Este escenario no tiene puentes.</p>
      )}
    </Panel>
  );
}

/**
 * One bridge: resistance bar and repair status.
 *
 * @param props.bridge Bridge state.
 * @param props.repairs Reconstruction rules.
 * @param props.now Current logical time.
 */
function BridgeRow({ bridge, repairs, now }: { bridge: BridgeState; repairs: RepairSettings; now: number }) {
  const ratio = bridge.max_resistance ? bridge.current_resistance / bridge.max_resistance : 0;
  const status = describeRepair(bridge, repairs, now);
  return (
    <li className={`bridge-row ${bridge.destroyed ? "is-destroyed" : ""}`}>
      <div className="flex items-center justify-between gap-2 text-xs">
        <span className="flex items-center gap-1.5 font-medium text-slate-100">
          <Construction size={13} className={bridge.destroyed ? "text-rose-300" : "text-amber-300"} />
          {bridge.id} <span className="text-slate-400">· {bridge.v1} – {bridge.v2}</span>
        </span>
        <span className="tabular-nums text-slate-300">
          {bridge.current_resistance}/{bridge.max_resistance}
        </span>
      </div>
      <span className="hp-bar mt-1">
        <span
          className={ratio > 0.5 ? "is-high" : ratio > 0 ? "is-mid" : "is-low"}
          style={{ width: `${Math.max(ratio, bridge.destroyed ? 0 : 0.04) * 100}%` }}
        />
      </span>
      {status && (
        <p className={`mt-1 flex items-center gap-1 text-[11px] ${bridge.destroyed ? "text-rose-200" : "text-slate-400"}`}>
          {bridge.engineer_ids.length > 0 && <HardHat size={11} />}
          {status}
        </p>
      )}
    </li>
  );
}

/**
 * Spanish sentence with the repair status of a bridge.
 *
 * @param bridge Bridge state.
 * @param repairs Reconstruction rules and missing engineers.
 * @param now Current logical time.
 * @returns Sentence, or null for an intact bridge without repair.
 */
function describeRepair(bridge: BridgeState, repairs: RepairSettings, now: number): string | null {
  const crew = bridge.engineer_ids.join(", ");
  switch (bridge.repair_status) {
    case "travelling":
      return bridge.crew_arrival === null
        ? `Destruido · ${crew} detenidos sin ruta hacia ${bridge.repair_site}`
        : `Destruido · ${crew} en camino a ${bridge.repair_site} (llegan en ${formatSeconds(Math.max(0, bridge.crew_arrival - now))})`;
    case "repairing":
      return `Reconstruyendo · listo en ${formatSeconds(Math.max(0, (bridge.rebuild_at ?? now) - now))}`;
    case "returning":
      return `Reconstruido · ${crew} vuelven a la base`;
    default:
      break;
  }
  if (bridge.queue_position === null) return null;
  const missing =
    bridge.queue_position === 1 && repairs.engineers_missing > 0
      ? ` · faltan ${repairs.engineers_missing} ingenieros`
      : "";
  return `Destruido · en cola #${bridge.queue_position}${missing}`;
}
