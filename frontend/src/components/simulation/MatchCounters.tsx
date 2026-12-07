import { Clock, Waves } from "lucide-react";
import { formatClock } from "../../presentation/formatters";
import type { SimulationState } from "../../types/simulation";

interface MatchCountersProps {
  state: SimulationState;
}

/**
 * Elapsed time and current wave, always visible above the plane.
 *
 * The clock shows the logical time as minutes and seconds against the
 * resistance limit (``time_limit``, the only way to win). The wave counter
 * shows the wave on the field and how many were already destroyed.
 *
 * @param props.state Current simulation state (time, limit, convoy wave and
 *   waves defeated).
 */
export function MatchCounters({ state }: MatchCountersProps) {
  return (
    <div className="flex shrink-0 items-center gap-2" aria-live="polite">
      <span className="match-counter" title="Tiempo transcurrido / límite de resistencia">
        <Clock size={15} className="text-cyan-300" />
        <span className="match-counter-value">{formatClock(state.time)}</span>
        <span className="text-slate-500">/ {formatClock(state.time_limit)}</span>
      </span>
      <span className="match-counter" title="Oleada en el campo y oleadas destruidas">
        <Waves size={15} className="text-rose-300" />
        <span className="match-counter-value">Oleada {state.convoy.wave}</span>
        <span className="text-slate-500">
          · {state.waves_defeated} {state.waves_defeated === 1 ? "destruida" : "destruidas"}
        </span>
      </span>
    </div>
  );
}
