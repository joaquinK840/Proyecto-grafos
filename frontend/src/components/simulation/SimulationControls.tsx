import { Pause, Play, RotateCcw, StepForward } from "lucide-react";
import { RESULT_LABELS } from "../../presentation/simulationStatus";
import { formatSeconds } from "../../presentation/formatters";
import type { SimulationState } from "../../types/simulation";

const SPEEDS = [1, 2, 5, 10];

interface SimulationControlsProps {
  state: SimulationState;
  isPlaying: boolean;
  isBusy: boolean;
  speed: number;
  onSpeedChange: (speed: number) => void;
  onTogglePlay: () => void;
  onStep: () => void;
  onReset: () => void;
}

/**
 * Playback controls of the confrontation: play/pause, step, restart,
 * speed, status and a bar with the time used of the resistance limit (the
 * elapsed mm:ss is shown by ``MatchCounters`` above the plane).
 *
 * Play starts the logical clock if it is still in setup. The speed only
 * changes how many logical seconds are requested per frame; the clock
 * itself always lives in the backend.
 *
 * @param props.state Current simulation state.
 * @param props.isPlaying Whether automatic playback is on.
 * @param props.isBusy Whether a request is in progress.
 * @param props.speed Logical seconds per real second.
 * @param props.onSpeedChange Called with the new speed.
 * @param props.onTogglePlay Start/pause.
 * @param props.onStep Advance one logical second.
 * @param props.onReset Create a new confrontation.
 */
export function SimulationControls({
  state,
  isPlaying,
  isBusy,
  speed,
  onSpeedChange,
  onTogglePlay,
  onStep,
  onReset,
}: SimulationControlsProps) {
  const finished = state.status !== "setup" && state.status !== "running";
  const progress = Math.min(state.time / state.time_limit, 1);

  return (
    <div className="step-control">
      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          className="icon-button is-primary"
          onClick={onTogglePlay}
          disabled={finished}
          aria-label={isPlaying ? "Pausar" : "Reproducir"}
        >
          {isPlaying ? <Pause size={16} /> : <Play size={16} />}
        </button>
        <button
          type="button"
          className="icon-button"
          onClick={onStep}
          disabled={state.status !== "running" || isPlaying || isBusy}
          aria-label="Avanzar 1 segundo"
        >
          <StepForward size={16} />
        </button>
        <button type="button" className="icon-button" onClick={onReset} aria-label="Reiniciar">
          <RotateCcw size={15} />
        </button>
        <div role="radiogroup" aria-label="Velocidad" className="segmented ml-1">
          {SPEEDS.map((option) => (
            <button
              key={option}
              type="button"
              role="radio"
              aria-checked={speed === option}
              onClick={() => onSpeedChange(option)}
              className={`segmented-option px-2 ${speed === option ? "is-active" : ""}`}
            >
              ×{option}
            </button>
          ))}
        </div>
        <span className={`status-pill ml-auto ${finished ? "is-off" : "is-ok"}`}>{RESULT_LABELS[state.status]}</span>
      </div>
      <div className="coverage-bar mt-3" role="progressbar" aria-label="Tiempo transcurrido" aria-valuenow={Math.round(progress * 100)} aria-valuemin={0} aria-valuemax={100}>
        <span style={{ width: `${progress * 100}%` }} />
      </div>
      <p className="mt-2 text-xs text-slate-400">
        Combate cada {formatSeconds(state.combat_interval)} · α = {state.alpha} · β = {state.beta} ·
        recompensas obtenidas: {state.rewards}
      </p>
    </div>
  );
}
