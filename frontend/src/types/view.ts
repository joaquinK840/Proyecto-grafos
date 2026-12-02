import type { GraphKind } from "./graph";

/** Views of the dashboard: one per graph plus the tower planning. */
export type DashboardView = GraphKind | "towers";
