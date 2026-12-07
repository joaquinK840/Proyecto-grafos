import type { ReactNode } from "react";

/** One tab of a ``TabbedPanel``. */
export interface PanelTab<Id extends string> {
  id: Id;
  label: string;
  /** Optional short counter shown next to the label (for example "3/8"). */
  badge?: string | number;
  /** Content shown while the tab is active. */
  content: ReactNode;
}

interface TabbedPanelProps<Id extends string> {
  tabs: PanelTab<Id>[];
  active: Id;
  onChange: (id: Id) => void;
  /** Accessible name of the tab list. */
  label: string;
  className?: string;
}

/**
 * Card whose body switches between several tabs, so many panels share the
 * space of one and the page does not need to scroll.
 *
 * The body scrolls by itself: up to 32rem on small screens and, from the
 * ``xl`` breakpoint, the whole height the parent gives it. Panels placed in
 * a tab lose their own card frame (``.tab-body > .panel`` in ``index.css``)
 * so they do not look nested.
 *
 * @param props.tabs Tabs in display order.
 * @param props.active Id of the visible tab.
 * @param props.onChange Called with the id of a clicked tab.
 * @param props.label Accessible name of the tab list.
 * @param props.className Extra classes of the card (for example ``flex-1``).
 */
export function TabbedPanel<Id extends string>({ tabs, active, onChange, label, className = "" }: TabbedPanelProps<Id>) {
  const current = tabs.find((tab) => tab.id === active) ?? tabs[0];
  return (
    <section className={`panel flex min-h-0 flex-col ${className}`}>
      <div role="tablist" aria-label={label} className="panel-tabs">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            type="button"
            role="tab"
            aria-selected={tab.id === current.id}
            className={`panel-tab ${tab.id === current.id ? "is-active" : ""}`}
            onClick={() => onChange(tab.id)}
          >
            {tab.label}
            {tab.badge !== undefined && <span className="panel-tab-badge">{tab.badge}</span>}
          </button>
        ))}
      </div>
      <div role="tabpanel" className="tab-body max-h-[32rem] min-h-0 flex-1 overflow-y-auto xl:max-h-none">
        {current.content}
      </div>
    </section>
  );
}
