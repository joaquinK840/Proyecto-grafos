/**
 * API contracts for `/api/simulation` (logical clock, point 11).
 * They mirror the backend `SimulationStateResponse` schema.
 */

/** State of the confrontation. */
export type SimulationStatus =
  | "setup"
  | "running"
  | "victory_elimination"
  | "defeat"
  | "victory_resistance";

/** Soldier specialties. */
export type SoldierType = "infantry" | "sniper" | "artillery";

/** Kinds of log entries. */
export type LogKind =
  | "simulation_started"
  | "convoy_decision"
  | "convoy_arrival"
  | "attack"
  | "unit_destroyed"
  | "finished";

/** One line of the simulation log; `data` depends on `kind`. */
export interface LogEntry {
  time: number;
  kind: LogKind;
  data: Record<string, unknown>;
}

/** One machine of the convoy. */
export interface EnemyUnitState {
  id: string;
  type: "tank" | "truck" | "robot";
  resistance: number;
  max_resistance: number;
  reward: number;
  alive: boolean;
}

/** The enemy formation (one shared position). */
export interface ConvoyState {
  status: "at_vertex" | "in_corridor";
  x: number;
  y: number;
  current_vertex: string;
  previous_vertex: string | null;
  corridor_id: string | null;
  arrival_time: number | null;
  visited: string[];
  planned_route: string[];
  alive_count: number;
  units: EnemyUnitState[];
}

/** A stationed soldier. */
export interface SoldierState {
  id: string;
  type: SoldierType;
  damage: number;
  attack_frequency: number;
  effective_range: number;
  next_attack_at: number | null;
}

/** A built tower. */
export interface TowerState {
  id: string;
  x: number;
  y: number;
  height: number;
  free_capacity: number;
  soldiers: SoldierState[];
}

/** Whole confrontation at the current logical time. */
export interface SimulationState {
  time: number;
  status: SimulationStatus;
  time_limit: number;
  combat_interval: number;
  alpha: number;
  beta: number;
  rewards: number;
  convoy: ConvoyState;
  towers: TowerState[];
  /** Entries produced by the last advance. */
  new_log: LogEntry[];
  /** Latest entries of the whole log. */
  recent_log: LogEntry[];
}
