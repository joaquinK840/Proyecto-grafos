import { FLIGHT_STATUS_LABELS } from "../../presentation/flightStatus";
import { formatCountdown, formatRoute, sequenceNumber } from "../../presentation/formatters";
import { soldierNamesOf } from "../../presentation/soldierCatalog";
import { HELICOPTER_SPRITE } from "../../presentation/unitSprites";
import type { FlightState, SimulationState } from "../../types/simulation";
import { UnitSprite } from "../ui/UnitSprite";

/**
 * Active helicopter operations with a hint on how to follow them (point 9).
 *
 * @param props.state Current confrontation (flights, soldiers, status and time).
 * @returns Nothing when there is no flight.
 */
export function FlightList({ state }: { state: SimulationState }) {
  if (state.flights.length === 0) return null;
  const soldierNames = soldierNamesOf(state.soldiers);
  return (
    <div className="mt-4 space-y-2">
      <p role="status" className="rounded-lg border border-cyan-400/20 bg-cyan-950/30 px-3 py-2 text-xs text-cyan-100">
        {state.status === "setup"
          ? "Vuelo autorizado y reservado. El reloj está detenido: pulsa Reproducir para iniciar el despliegue."
          : "Sigue el marcador celeste en el grafo; puedes pausar o avanzar el reloj desde los controles."}
      </p>
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Operaciones aéreas</p>
      {state.flights.map((flight) => (
        <FlightRow key={flight.id} flight={flight} now={state.time} soldierNames={soldierNames} />
      ))}
    </div>
  );
}

/**
 * One helicopter operation: phase, time to finish, passengers, route and reserved towers.
 *
 * @param props.flight Flight state.
 * @param props.now Current logical time.
 * @param props.soldierNames Spanish name of every soldier id.
 */
function FlightRow({
  flight,
  now,
  soldierNames,
}: {
  flight: FlightState;
  now: number;
  soldierNames: Map<string, string>;
}) {
  const statusLabel = FLIGHT_STATUS_LABELS[flight.status].long;
  return (
    <div className="flight-row">
      <div className="flex items-center justify-between gap-2">
        <span className="flex items-center gap-1.5 font-medium text-slate-100">
          <UnitSprite src={HELICOPTER_SPRITE} alt="Helicóptero" size="sm" />
          Vuelo {sequenceNumber(flight.id)} · Helicóptero {sequenceNumber(flight.helicopter_id)}
        </span>
        <span className="text-slate-300">
          {flight.arrival_time === null
            ? statusLabel
            : `${statusLabel} · operación completa en ${formatCountdown(flight.arrival_time, now)}`}
        </span>
      </div>
      <p className="mt-0.5 text-slate-400">
        {flight.unit_ids.map((id) => soldierNames.get(id) ?? "Soldado").join(", ")} · ruta {formatRoute(flight.route)}
      </p>
      {flight.planned_tower_ids.length > 0 && (
        <p className="text-[11px] text-slate-500">Distribución reservada: {formatRoute(flight.planned_tower_ids)}</p>
      )}
    </div>
  );
}