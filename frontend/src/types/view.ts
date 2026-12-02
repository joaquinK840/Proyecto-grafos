import type { GraphKind } from "./graph";

/** Views of the dashboard: one per graph, the tower planning and the simulation. */
export type DashboardView = GraphKind | "towers" | "simulation";
