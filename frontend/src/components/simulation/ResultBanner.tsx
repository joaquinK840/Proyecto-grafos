import { ShieldCheck, ShieldX } from "lucide-react";
import { formatSeconds } from "../../presentation/formatters";
import { RESULT_LABELS } from "../../presentation/simulationLog";
import type { SimulationState } from "../../types/simulation";

interface ResultBannerProps {
  state: SimulationState;
}

/** Explanation of each final result (point 11). */
const RESULT_DETAILS: Record<string, string> = {
  victory_elimination: "Todas las máquinas enemigas fueron destruidas.",
  defeat: "Al menos una máquina viva llegó a la salida del laberinto.",
  victory_resistance: "Se alcanzó el límite de tiempo sin llegada enemiga.",
};

/**
 * Result of the confrontation, shown once it has ended.
 *
 * @param props.state Finished simulation state.
 */
export function ResultBanner({ state }: ResultBannerProps) {
  if (state.status === "setup" || state.status === "running") return null;
  const isDefeat = state.status === "defeat";
  const Icon = isDefeat ? ShieldX : ShieldCheck;

  return (
    <div className={`result-banner ${isDefeat ? "is-defeat" : "is-victory"}`} role="status">
      <Icon size={30} />
      <div>
        <p className="text-lg font-bold">{RESULT_LABELS[state.status]}</p>
        <p className="text-sm opacity-90">
          {RESULT_DETAILS[state.status]} t = {formatSeconds(state.time)} · recompensas {state.rewards} ·{" "}
          {state.convoy.alive_count} máquinas vivas.
        </p>
      </div>
    </div>
  );
}
