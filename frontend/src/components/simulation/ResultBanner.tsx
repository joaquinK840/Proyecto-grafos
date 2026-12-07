import { ShieldCheck, ShieldX } from "lucide-react";
import { formatClock } from "../../presentation/formatters";
import { RESULT_DETAILS, RESULT_LABELS } from "../../presentation/simulationStatus";
import type { SimulationState } from "../../types/simulation";

interface ResultBannerProps {
  state: SimulationState;
}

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
          {RESULT_DETAILS[state.status]} Tiempo {formatClock(state.time)} · oleadas destruidas{" "}
          {state.waves_defeated} · recompensas {state.rewards} · oleada {state.convoy.wave} con{" "}
          {state.convoy.alive_count} máquinas vivas.
        </p>
      </div>
    </div>
  );
}
