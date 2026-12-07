/**
 * API contracts for `/api/simulation` (logical clock, point 11).
 * They mirror the backend `SimulationStateResponse` schema.
 */

/** State of the confrontation. */
export type SimulationStatus =
  | "setup"
  | "running"
  | "defeat"
  | "victory_resistance";

/** Soldier specialties. */
export type SoldierType = "infantry" | "sniper" | "artillery";

/** Ground transport modes (point 7): on foot 1 soldier, by motorcycle 1 or 2. */
export type TravelMode = "foot" | "moto";

/** Where a bought soldier is. */
export type SoldierStatus = "at_base" | "at_position" | "in_transit" | "in_tower";

/** Kinds of log entries. */
export type LogKind =
  | "simulation_started"
  | "convoy_decision"
  | "convoy_arrival"
  | "attack"
  | "unit_destroyed"
  | "finished"
  | "soldier_recruited"
  | "transport_ordered"
  | "transport_rerouted"
  | "transport_stalled"
  | "transport_resumed"
  | "transport_completed"
  | "engineer_recruited"
  | "helicopter_recruited"
  | "bridge_destroyed"
  | "repair_waiting"
  | "repair_dispatched"
  | "repair_started"
  | "bridge_rebuilt"
  | "engineers_returned"
  | "flight_ordered"
  | "flight_pickup"
  | "flight_distribution"
  | "flight_completed"
  | "flight_cancelled"
  | "tower_built"
  | "wave_started"
  | "wave_defeated";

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

/** Machines of one wave, by type. */
export interface WaveComposition {
  robot: number;
  truck: number;
  tank: number;
}

/** The enemy formation of the current wave (one shared position). */
export interface ConvoyState {
  /** Number of the wave on the field (1, 2, ...). */
  wave: number;
  /** What the following wave will bring. */
  next_wave: WaveComposition;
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
  /** Attacks per second (table of point 5). */
  attack_frequency: number;
  /** Seconds between two attacks (1 / attack_frequency). */
  attack_period: number;
  effective_range: number;
  next_attack_at: number | null;
  /** Seconds left until it may fire again (0 = ready). */
  ready_in: number;
  /** Whether the convoy is within its effective range now. */
  in_range: boolean;
}

/** A built tower. */
export interface TowerState {
  id: string;
  x: number;
  y: number;
  height: number;
  free_capacity: number;
  /** Soldiers on their way with a confirmed place. */
  reservations: string[];
  soldiers: SoldierState[];
}

/** Any bought soldier and where it is. */
export interface RosterSoldier {
  id: string;
  type: SoldierType;
  status: SoldierStatus;
  /** GE vertex where it stands; null while in transit. */
  location_id: string | null;
  trip_id: string | null;
  /** Active helicopter operation, including the approach to pickup. */
  flight_id: string | null;
}

/** Configured helicopter and its current position and use count. */
export interface HelicopterState {
  id: string;
  status: "available" | "in_flight" | "exhausted";
  speed: number;
  cost: number;
  uses_remaining: number;
  max_uses: number;
  current_vertex_id: string;
  target_vertex_id: string | null;
  flight_id: string | null;
  x: number;
  y: number;
}

/** Purchase limits and costs configured by the scenario. */
export interface HelicopterSettingsState {
  max_count: number;
  speed: number;
  purchase_cost: number;
  flight_cost: number;
  max_uses: number;
}

/** Price of a tower and how many may be built (K). */
export interface TowerSettingsState {
  cost: number;
  limit: number;
}

/** Purchase prices for the scenario's soldier specialties. */
export interface SoldierPurchaseCostsState {
  infantry: number;
  sniper: number;
  artillery: number;
}

/** Active helicopter operation, including all planned distribution stops. */
export interface FlightState {
  id: string;
  helicopter_id: string;
  status: "approaching" | "in_flight" | "returning";
  unit_ids: string[];
  onboard_ids: string[];
  origin_id: string;
  destination_id: string;
  route: string[];
  next_vertex_id: string | null;
  arrival_time: number | null;
  planned_tower_ids: string[];
  x: number;
  y: number;
}

/** Why a group travels over GE. */
export type TripPurpose = "transport" | "repair_outbound" | "repair_return";

/** An active ground trip: soldier transport or repair crew walk. */
export interface TripState {
  id: string;
  purpose: TripPurpose;
  /** Repair job of a crew walk; null for transports. */
  job_id: string | null;
  mode: TravelMode;
  /** Soldiers or engineers that travel. */
  unit_ids: string[];
  origin_id: string;
  destination_id: string;
  status: "moving" | "stalled";
  current_vertex_id: string;
  edge_id: string | null;
  next_vertex_id: string | null;
  /** Vertex ids still to travel, from the current vertex. */
  route: string[];
  /** Estimated arrival at the destination; null when stalled. */
  arrival_time: number | null;
  x: number;
  y: number;
}

/** An engineer of the repair crews. */
export interface EngineerState {
  id: string;
  status: "at_base" | "in_transit" | "repairing";
  location_id: string | null;
  job_id: string | null;
}

/** A GE bridge during the confrontation (point 8). */
export interface BridgeState {
  id: string;
  v1: string;
  v2: string;
  current_resistance: number;
  max_resistance: number;
  destroyed: boolean;
  /** 1-based place in the repair queue; null when not queued. */
  queue_position: number | null;
  repair_status: "travelling" | "repairing" | "returning" | null;
  repair_site: string | null;
  engineer_ids: string[];
  /** Estimated arrival of the crew at the bridge. */
  crew_arrival: number | null;
  /** Time the bridge is restored (while repairing). */
  rebuild_at: number | null;
}

/** Reconstruction rules and their current situation. */
export interface RepairSettings {
  rebuild_time: number;
  /** Engineers each repair needs. */
  crew_size: number;
  engineer_cost: number;
  engineers_at_base: number;
  /** Engineers still to buy for the next queued bridge. */
  engineers_missing: number;
}

/** Money of the resistance (point 10). */
export interface BudgetState {
  available: number;
  reserved: number;
}

/** Whole confrontation at the current logical time. */
export interface SimulationState {
  time: number;
  status: SimulationStatus;
  time_limit: number;
  combat_interval: number;
  alpha: number;
  beta: number;
  base_id: string;
  budget: BudgetState;
  rewards: number;
  /** Waves completely destroyed so far. */
  waves_defeated: number;
  convoy: ConvoyState;
  towers: TowerState[];
  tower_settings: TowerSettingsState;
  /** Candidates proposed by the tower plan (point 4); only a suggestion. */
  suggested_tower_ids: string[];
  soldiers: RosterSoldier[];
  engineers: EngineerState[];
  soldier_purchase_costs: SoldierPurchaseCostsState;
  bridges: BridgeState[];
  repairs: RepairSettings;
  helicopter_settings: HelicopterSettingsState;
  trips: TripState[];
  helicopters: HelicopterState[];
  flights: FlightState[];
  /** Entries produced by the last advance. */
  new_log: LogEntry[];
  /** Latest entries of the whole log. */
  recent_log: LogEntry[];
}
