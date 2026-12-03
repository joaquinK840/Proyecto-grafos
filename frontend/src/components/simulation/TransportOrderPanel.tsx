import { useState } from "react";
import { Bike, Footprints, HardHat, PauseCircle, Send } from "lucide-react";
import { POSITION_STYLES } from "../../presentation/elevatedGraphView";
import { formatSeconds } from "../../presentation/formatters";
import {
  formatSoldierName,
  formatSoldierCount,
  SOLDIER_LABELS,
  TRAVEL_MODE_CAPACITY,
  TRAVEL_MODE_LABELS,
} from "../../presentation/soldierCatalog";
import { SOLDIER_SPRITES } from "../../presentation/unitSprites";
import type { TransportOrder } from "../../services/simulationApi";
import type { VertexGE } from "../../types/graph";
import type { RosterSoldier, SimulationState, SoldierType, TravelMode, TripState } from "../../types/simulation";
import { Panel } from "../ui/Panel";
import { UnitSprite } from "../ui/UnitSprite";

interface TransportOrderPanelProps {
  state: SimulationState;
  /** GE positions (possible origins and destinations). */
  positions: VertexGE[];
  /** False once the confrontation ended. */
  enabled: boolean;
  /** Send the order; resolves to true when the backend accepted it. */
  onOrder: (order: TransportOrder) => Promise<boolean>;
}

/**
 * Ground transport orders (point 7) and the list of active transports.
 *
 * The user picks where the soldiers are (only positions with available
 * soldiers), which soldiers go (1 on foot, 1 or 2 by motorcycle), where
 * they go (any GE position; built towers show their free places counting
 * reservations) and the mode. The backend runs every check of point 7 and
 * answers with the reason when it rejects the order; the form only helps
 * to build valid requests.
 *
 * @param props.state Current confrontation (soldiers, towers and trips).
 * @param props.positions GE vertices.
 * @param props.enabled Whether orders are still allowed.
 * @param props.onOrder Send an order.
 */
export function TransportOrderPanel({ state, positions, enabled, onOrder }: TransportOrderPanelProps) {
  const [originChoice, setOriginChoice] = useState("");
  const [destinationChoice, setDestinationChoice] = useState("");
  const [mode, setMode] = useState<TravelMode>("moto");
  const [selected, setSelected] = useState<string[]>([]);

  const available = state.soldiers.filter(
    (soldier) => soldier.status !== "in_transit" && !soldier.flight_id && !soldier.trip_id,
  );
  const origins = originsOf(available, state.base_id);
  const originId = origins.includes(originChoice) ? originChoice : (origins[0] ?? "");
  const atOrigin = available.filter((soldier) => soldier.location_id === originId);
  const capacity = TRAVEL_MODE_CAPACITY[mode];
  const chosen = selected.filter((id) => atOrigin.some((soldier) => soldier.id === id)).slice(0, capacity);
  const destinations = positions.filter((position) => position.id !== originId);
  const destinationId = destinations.some((position) => position.id === destinationChoice)
    ? destinationChoice
    : "";
  const freeByTower = new Map(state.towers.map((tower) => [tower.id, tower.free_capacity]));
  const typeOf = new Map(state.soldiers.map((soldier) => [soldier.id, soldier.type]));
  const nameOf = new Map(
    state.soldiers.map((soldier) => [
      soldier.id,
      formatSoldierName(soldier.type, soldier.id),
    ]),
  );

  /**
   * Add or remove a soldier from the order, respecting the mode capacity.
   *
   * @param soldierId Soldier clicked.
   */
  function toggleSoldier(soldierId: string) {
    setSelected(chosen.includes(soldierId) ? chosen.filter((id) => id !== soldierId) : [...chosen, soldierId]);
  }

  /** Send the order and clear the soldier selection when accepted. */
  async function submit() {
    const accepted = await onOrder({ originId, destinationId, mode, soldierIds: chosen });
    if (accepted) setSelected([]);
  }

  return (
    <Panel
      title="Traslado terrestre"
      description="A pie viaja 1 soldado por operación; en moto, 1 o 2 juntos. Mientras viajan no atacan."
    >
      {origins.length === 0 ? (
        <p className="text-sm text-slate-400">Compra soldados: aparecerán en la base listos para trasladarse.</p>
      ) : (
        <div className="space-y-3">
          <div className="grid gap-2 sm:grid-cols-2">
            <label className="text-xs text-slate-400">
              Origen
              <select
                className="field-control mt-1 text-sm"
                value={originId}
                onChange={(event) => setOriginChoice(event.target.value)}
                disabled={!enabled}
              >
                {origins.map((id) => (
                  <option key={id} value={id}>
                    {id} ({formatSoldierCount(
                      available.filter((soldier) => soldier.location_id === id).length,
                    )})
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs text-slate-400">
              Destino
              <select
                className="field-control mt-1 text-sm"
                value={destinationId}
                onChange={(event) => setDestinationChoice(event.target.value)}
                disabled={!enabled}
              >
                <option value="">Elige una posición…</option>
                {destinations.map((position) => (
                  <option key={position.id} value={position.id}>
                    {describeDestination(position, freeByTower.get(position.id))}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="mode-toggle" role="group" aria-label="Medio de transporte">
              {(["foot", "moto"] as TravelMode[]).map((option) => (
                <button
                  key={option}
                  type="button"
                  className={mode === option ? "is-active" : ""}
                  onClick={() => setMode(option)}
                  disabled={!enabled}
                >
                  {option === "foot" ? <Footprints size={13} className="mr-1 inline" /> : <Bike size={13} className="mr-1 inline" />}
                  {TRAVEL_MODE_LABELS[option]} · {TRAVEL_MODE_CAPACITY[option]}
                </button>
              ))}
            </div>
            <span className="text-xs text-slate-400">
              {chosen.length}/{capacity} seleccionados
            </span>
          </div>

          <ul className="flex flex-wrap gap-2">
            {atOrigin.map((soldier) => {
              const isChosen = chosen.includes(soldier.id);
              return (
                <li key={soldier.id}>
                  <label
                    className={`flex cursor-pointer items-center gap-1.5 rounded-lg border px-2 py-1 text-xs ${
                      isChosen ? "border-indigo-400 bg-indigo-500/20 text-white" : "border-slate-700 text-slate-300"
                    }`}
                  >
                    <input
                      type="checkbox"
                      className="accent-indigo-500"
                      checked={isChosen}
                      onChange={() => toggleSoldier(soldier.id)}
                      disabled={!enabled || (!isChosen && chosen.length >= capacity)}
                    />
                    <UnitSprite src={SOLDIER_SPRITES[soldier.type]} alt="" size="sm" />
                    {formatSoldierName(soldier.type, soldier.id)}
                  </label>
                </li>
              );
            })}
          </ul>

          <button
            type="button"
            className="button-primary w-full gap-2 text-sm"
            onClick={() => void submit()}
            disabled={!enabled || chosen.length === 0 || !destinationId}
          >
            <Send size={14} />
            Ordenar traslado
          </button>
        </div>
      )}

      {state.trips.length > 0 && (
        <div className="mt-4 space-y-2">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">En curso</p>
          {state.trips.map((trip) => (
            <TripRow key={trip.id} trip={trip} now={state.time} typeOf={typeOf} nameOf={nameOf} />
          ))}
        </div>
      )}
    </Panel>
  );
}

/**
 * Positions where there are soldiers that can receive an order.
 *
 * @param soldiers Soldiers that are not in transit.
 * @param baseId Base id (listed first).
 * @returns Unique location ids, base first, then alphabetical.
 */
function originsOf(soldiers: RosterSoldier[], baseId: string): string[] {
  const ids = [...new Set(soldiers.map((soldier) => soldier.location_id).filter((id): id is string => id !== null))];
  return ids.sort((a, b) => (a === baseId ? -1 : b === baseId ? 1 : a.localeCompare(b)));
}

/**
 * Text of a destination option.
 *
 * @param position GE vertex.
 * @param free Free places when it is a built tower (undefined otherwise).
 * @returns For example "T1 · torre (2 libres)" or "P1 · Tránsito".
 */
function describeDestination(position: VertexGE, free: number | undefined): string {
  if (free !== undefined) return `${position.id} · torre (${free} libres)`;
  return `${position.id} · ${POSITION_STYLES[position.position_type].label}`;
}

/** Spanish title of the repair crew walks. */
const CREW_TITLES: Record<string, string> = {
  repair_outbound: "Cuadrilla · ida al puente",
  repair_return: "Cuadrilla · vuelta a la base",
};

/**
 * One active trip: a soldier transport (with the sprites of its soldiers)
 * or the walk of a repair crew.
 *
 * @param props.trip Trip state.
 * @param props.now Current logical time.
 * @param props.typeOf Specialty of every soldier id.
 */
function TripRow({
  trip,
  now,
  typeOf,
  nameOf,
}: {
  trip: TripState;
  now: number;
  typeOf: Map<string, SoldierType>;
  nameOf: Map<string, string>;
}) {
  const stalled = trip.status === "stalled";
  const crewTitle = CREW_TITLES[trip.purpose];
  return (
    <div className={`trip-row ${stalled ? "is-stalled" : crewTitle ? "is-crew" : ""}`}>
      <div className="flex items-center justify-between gap-2">
        <span className="flex items-center gap-1.5 font-medium text-slate-100">
          {crewTitle && <HardHat size={14} className="text-orange-300" />}
          {trip.unit_ids.map((id) => {
            const type = typeOf.get(id);
            return type ? <UnitSprite key={id} src={SOLDIER_SPRITES[type]} alt={SOLDIER_LABELS[type]} size="sm" /> : null;
          })}
          {trip.id} · {crewTitle ?? TRAVEL_MODE_LABELS[trip.mode]}
        </span>
        <span className="tabular-nums text-slate-300">
          {stalled || trip.arrival_time === null ? (
            <span className="inline-flex items-center gap-1 text-yellow-200">
              <PauseCircle size={12} /> detenido en {trip.current_vertex_id}
            </span>
          ) : (
            `llega en ${formatSeconds(Math.max(0, trip.arrival_time - now))}`
          )}
        </span>
      </div>
      <p className="mt-0.5 text-slate-400">
        {trip.unit_ids.map((id) => nameOf.get(id) ?? id).join(", ")} · {trip.origin_id} → {trip.destination_id}
      </p>
      <p className="text-[11px] text-slate-500">
        {stalled ? "Sin ruta: reanudará cuando vuelva la conectividad." : `Ruta: ${trip.route.join(" → ")}`}
      </p>
    </div>
  );
}
