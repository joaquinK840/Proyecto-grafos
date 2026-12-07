import { Activity, GitBranch, RefreshCw } from "lucide-react";

interface AppHeaderProps {
  isLoading: boolean;
  onRefresh: () => void;
  /**
   * One short row (smaller mark and title, no tagline): used by the
   * simulation view so the plane gets the screen height.
   */
  compact?: boolean;
}

/**
 * Page header: project mark and title, system status and the button that
 * reloads the scenario summary from the server.
 *
 * @param props.isLoading Whether a reload is in progress (spins the icon).
 * @param props.onRefresh Reload the scenario summary.
 * @param props.compact Draw the short one-row version.
 */
export function AppHeader({ isLoading, onRefresh, compact = false }: AppHeaderProps) {
  if (compact) {
    return (
      <header className="flex items-center justify-between gap-4 border-b border-slate-800/80 pb-3">
        <div className="flex items-center gap-3">
          <div className="brand-mark is-compact">
            <GitBranch size={18} strokeWidth={2} />
          </div>
          <h1 className="text-lg font-bold tracking-tight text-white">Centro de operaciones</h1>
          <span className="hidden text-xs text-slate-400 sm:inline">Defensa del corredor · Grafos GE y GM</span>
        </div>
        <button type="button" onClick={onRefresh} disabled={isLoading} className="button-secondary">
          <RefreshCw size={15} className={isLoading ? "animate-spin" : ""} />
          Actualizar
        </button>
      </header>
    );
  }

  return (
    <header className="flex flex-col gap-5 border-b border-slate-800/80 pb-6 lg:flex-row lg:items-end lg:justify-between">
      <div className="flex items-center gap-4">
        <div className="brand-mark">
          <GitBranch size={27} strokeWidth={2} />
        </div>
        <div>
          <div className="mb-1 flex items-center gap-2">
            <span className="rounded-full border border-cyan-400/20 bg-cyan-400/10 px-2.5 py-1 text-[10px] font-bold uppercase tracking-[0.18em] text-cyan-300">
              Proyecto SismoLab
            </span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-white sm:text-[2rem]">
            Centro de operaciones
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Defensa del corredor · Grafos GE y GM
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <div className="hidden items-center gap-2 rounded-xl border border-slate-800 bg-slate-950/50 px-3 py-2 text-xs text-slate-400 sm:flex">
          <Activity size={14} className="text-emerald-400" />
          Sistema en línea
        </div>
        <button
          type="button"
          onClick={onRefresh}
          disabled={isLoading}
          className="button-secondary"
        >
          <RefreshCw size={15} className={isLoading ? "animate-spin" : ""} />
          Actualizar
        </button>
      </div>
    </header>
  );
}
