import { Mountain, RadioTower, Route } from "lucide-react";
import type { DashboardView } from "../../types/view";

interface ViewSelectorProps {
  value: DashboardView;
  onChange: (view: DashboardView) => void;
  /** Small number shown next to each tab (vertices, towers...). */
  counts: Record<DashboardView, number | string>;
}

const OPTIONS: { view: DashboardView; label: string; icon: typeof Mountain }[] = [
  { view: "ge", label: "Grafo elevado GE", icon: Mountain },
  { view: "gm", label: "Laberinto GM", icon: Route },
  { view: "towers", label: "Torres", icon: RadioTower },
];

/**
 * Tabs to switch between the GE view, the GM view and the tower planning.
 *
 * @param props.value View currently shown.
 * @param props.onChange Called with the selected view.
 * @param props.counts Number shown in each tab.
 */
export function ViewSelector({ value, onChange, counts }: ViewSelectorProps) {
  return (
    <div role="tablist" aria-label="Vista" className="graph-tabs">
      {OPTIONS.map(({ view, label, icon: Icon }) => (
        <button
          key={view}
          type="button"
          role="tab"
          aria-selected={value === view}
          onClick={() => onChange(view)}
          className={`graph-tab ${value === view ? "is-active" : ""}`}
        >
          <Icon size={15} />
          {label}
          <span className="graph-tab-count">{counts[view]}</span>
        </button>
      ))}
    </div>
  );
}
