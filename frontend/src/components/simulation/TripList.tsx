import { HardHat, PauseCircle } from "lucide-react";
import { formatCountdown, formatRoute } from "../../presentation/formatters";
import { SOLDIER_LABELS, soldierNamesOf, TRAVEL_MODE_LABELS } from "../../presentation/soldierCatalog";
import { SOLDIER_SPRITES } from "../../presentation/unitSprites";
import type { SimulationState, SoldierType, TripState } from "../../types/simulation";
import { UnitSprite } from "../ui/UnitSprite";

/** Spanish title of the repair crew walks. */
const CREW_TITLES: Record<string, string> = {
  repair_outbound: "Cuadrilla · ida al puente",
  repair_return: "Cuadrilla · vuelta a la base",
};

/**
 * Active ground trips: soldier transports and repair crew walks (points 7 and 8).
 *
 * @param props.state Current confrontation (trips, soldiers and time).
 * @returns Nothing when there is no trip.
 */
export function TripList({ state }: { state: SimulationState }) {
  if (state.trips.length === 0) return null;
  const typeOf = new Map(state.soldiers.map((soldier) => [soldier.id, soldier.type]));
  const nameOf = soldierNamesOf(state.soldiers);
  return (
    <div className="mt-4 space-y-2">
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">En curso</p>
      {state.trips.map((trip) => (
        <TripRow key={trip.id} trip={trip} now={state.time} typeOf={typeOf} nameOf={nameOf} />
      ))}
    </div>
  );
}

/**
 * One active trip: a soldier transport (with the sprites of its soldiers)
 * or the walk of a repair crew.
 *
 * @param props.trip Trip state.
 * @param props.now Current logical time.
 * @param props.typeOf Specialty of every soldier id.
 * @param props.nameOf Spanish name of every soldier id.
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
            `llega en ${formatCountdown(trip.arrival_time, now)}`
          )}
        </span>
      </div>
      <p className="mt-0.5 text-slate-400">
        {trip.unit_ids.map((id) => nameOf.get(id) ?? id).join(", ")} · {trip.origin_id} → {trip.destination_id}
      </p>
      <p className="text-[11px] text-slate-500">
        {stalled ? "Sin ruta: reanudará cuando vuelva la conectividad." : `Ruta: ${formatRoute(trip.route)}`}
      </p>
    </div>
  );
}