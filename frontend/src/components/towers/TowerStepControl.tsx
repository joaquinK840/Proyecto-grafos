import { ChevronLeft, ChevronRight, Pause, Play, SkipBack, SkipForward } from "lucide-react";
import type { StepExplanation } from "../../presentation/towerStepExplanation";

interface TowerStepControlProps {
  step: number;
  total: number;
  isPlaying: boolean;
  explanation: StepExplanation;
  onStepChange: (step: number) => void;
  onTogglePlay: () => void;
}

/**
 * Player to walk through the iterative tower selection.
 *
 * Step 0 shows no towers and step N shows all of them; in between, the
 * canvas shows how the coverage grows tower by tower.
 *
 * @param props.step Current step (0..total).
 * @param props.total Number of chosen towers.
 * @param props.isPlaying Whether the automatic playback is running.
 * @param props.explanation Text that explains the current step.
 * @param props.onStepChange Called with the new step.
 * @param props.onTogglePlay Starts or pauses the playback.
 */
export function TowerStepControl({
  step,
  total,
  isPlaying,
  explanation,
  onStepChange,
  onTogglePlay,
}: TowerStepControlProps) {
  const go = (next: number) => onStepChange(Math.min(Math.max(next, 0), total));

  return (
    <div className="step-control">
      <div className="flex flex-wrap items-center gap-2">
        <button type="button" className="icon-button" onClick={() => go(0)} aria-label="Ir al inicio">
          <SkipBack size={15} />
        </button>
        <button type="button" className="icon-button" onClick={() => go(step - 1)} aria-label="Paso anterior">
          <ChevronLeft size={16} />
        </button>
        <button
          type="button"
          className="icon-button is-primary"
          onClick={onTogglePlay}
          aria-label={isPlaying ? "Pausar" : "Reproducir selección"}
          disabled={total === 0}
        >
          {isPlaying ? <Pause size={16} /> : <Play size={16} />}
        </button>
        <button type="button" className="icon-button" onClick={() => go(step + 1)} aria-label="Paso siguiente">
          <ChevronRight size={16} />
        </button>
        <button type="button" className="icon-button" onClick={() => go(total)} aria-label="Ir al final">
          <SkipForward size={15} />
        </button>
        <input
          type="range"
          min={0}
          max={total}
          value={step}
          onChange={(event) => go(Number(event.target.value))}
          className="step-slider"
          aria-label="Paso de la selección"
        />
        <span className="text-xs tabular-nums text-slate-400">
          {step} / {total}
        </span>
      </div>
      <div className="mt-3">
        <p className="text-sm font-semibold text-fuchsia-200">{explanation.title}</p>
        <p className="mt-1 text-sm leading-6 text-slate-300">{explanation.body}</p>
      </div>
    </div>
  );
}
