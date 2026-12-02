import type { ReactNode } from "react";

interface EmptyStateProps {
  icon: ReactNode;
  title: string;
  description: string;
  /** Tailwind height class, to match the canvas it replaces. */
  heightClass?: string;
}

/**
 * Placeholder shown where a drawing will appear (no data, loading...).
 *
 * @param props.icon Icon on top.
 * @param props.title Main text.
 * @param props.description Secondary text.
 * @param props.heightClass Height of the box.
 */
export function EmptyState({ icon, title, description, heightClass = "h-[30rem]" }: EmptyStateProps) {
  return (
    <div
      className={`graph-grid flex ${heightClass} flex-col items-center justify-center gap-3 rounded-xl px-6 text-center`}
    >
      <div className="text-indigo-300">{icon}</div>
      <div>
        <p className="font-medium text-slate-200">{title}</p>
        <p className="mt-1 text-sm text-slate-400">{description}</p>
      </div>
    </div>
  );
}
