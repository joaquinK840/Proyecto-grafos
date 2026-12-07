import type { ReactNode } from "react";

interface PanelProps {
  title: string;
  description?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
  /**
   * Stretch to the height of the parent: the panel becomes a flex column and
   * its body takes the remaining space (``min-h-0``), so a child with
   * ``flex-1`` can fill it or scroll inside it. Without a sized parent it
   * behaves like a normal panel.
   */
  fill?: boolean;
}

/**
 * Card with a header (title, optional description and action) and a body.
 *
 * @param props.title Header title.
 * @param props.description Optional text under the title.
 * @param props.action Optional element at the right of the header.
 * @param props.children Body content.
 * @param props.className Extra classes of the card.
 * @param props.fill Stretch to the parent height (see above).
 */
export function Panel({
  title,
  description,
  action,
  children,
  className = "",
  fill = false,
}: PanelProps) {
  return (
    <section className={`panel ${fill ? "flex h-full min-h-0 flex-col" : ""} ${className}`}>
      <header className="panel-header">
        <div>
          <h2 className="text-[15px] font-semibold text-slate-100">{title}</h2>
          {description && <p className="mt-1 text-xs leading-5 text-slate-400">{description}</p>}
        </div>
        {action}
      </header>
      <div className={`p-5 ${fill ? "flex min-h-0 flex-1 flex-col" : ""}`}>{children}</div>
    </section>
  );
}
