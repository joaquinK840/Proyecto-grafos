import { useState } from "react";
import { Plane } from "lucide-react";
import { formatSeconds } from "../../presentation/formatters";
import { formatSoldierCount, formatSoldierName } from "../../presentation/soldierCatalog";
import { HELICOPTER_SPRITE, SOLDIER_SPRITES } from "../../presentation/unitSprites";
import type { FlightOrder } from "../../services/simulationApi";
import type { FlightState, SimulationState } from "../../types/simulation";
import { Panel } from "../ui/Panel";
import { UnitSprite } from "../ui/UnitSprite";

interface FlightOrderPanelProps {
  state: SimulationState;
  enabled: boolean;
  onOrder: (order: FlightOrder) => Promise<boolean>;
}

/** Orders helicopter flights and summarizes active passenger distribution. */
export function FlightOrderPanel({ state, enabled, onOrder }: FlightOrderPanelProps) {
  const availableSoldiers = state.soldiers.filter(
    (soldier) => soldier.location_id !== null && !soldier.trip_id && !soldier.flight_id,
  );
  const origins = [...new Set(availableSoldiers.map((soldier) => soldier.location_id as string))]
    .sort((first, second) =>
      first === state.base_id ? -1 : second === state.base_id ? 1 : first.localeCompare(second),
    );
  const [originId, setOriginId] = useState("");
  const origin = origins.includes(originId) ? originId : (origins[0] ?? "");
  const soldiersAtOrigin = availableSoldiers.filter((soldier) => soldier.location_id === origin);
  const [selectedSoldierIds, setSelectedSoldierIds] = useState<string[]>([]);
  const chosen = selectedSoldierIds
    .filter((id) => soldiersAtOrigin.some((soldier) => soldier.id === id))
    .slice(0, 4);

  const availableHelicopters = state.helicopters.filter(
    (helicopter) => helicopter.status === "available" && helicopter.uses_remaining > 0,
  );
  const [helicopterChoice, setHelicopterChoice] = useState("");
  const helicopterId = availableHelicopters.some((helicopter) => helicopter.id === helicopterChoice)
    ? helicopterChoice
    : (availableHelicopters[0]?.id ?? "");
  const helicopter = availableHelicopters.find((item) => item.id === helicopterId);
  const canAffordFlight = helicopter !== undefined && state.budget.available >= helicopter.cost;

  const towers = state.towers;
  const [destinationChoice, setDestinationChoice] = useState("");
  const destinationId = towers.some((tower) => tower.id === destinationChoice)
    ? destinationChoice
    : (towers[0]?.id ?? "");
  const soldierNames = new Map(
    state.soldiers.map((soldier) => [
      soldier.id,
      formatSoldierName(soldier.type, soldier.id),
    ]),
  );
  const [sending, setSending] = useState(false);

  async function submit() {
    if (!helicopterId || !origin || !destinationId || chosen.length === 0) return;
    setSending(true);
    try {
      const accepted = await onOrder({
        helicopterId,
        originId: origin,
        destinationId,
        soldierIds: chosen,
      });
      if (accepted) setSelectedSoldierIds([]);
    } finally {
      setSending(false);
    }
  }

  return (
    <Panel
      title="Transporte aéreo"
      description="Autoriza hasta 4 soldados. El helicóptero vuela vacío a recogerlos, distribuye excedentes y regresa; pulsa Reproducir para ver el movimiento."
    >
      {origins.length === 0 ? (
        <p className="text-sm text-slate-400">No hay soldados disponibles para recoger.</p>
      ) : (
        <div className="space-y-3">
          <div className="grid gap-2 sm:grid-cols-3">
            <label className="text-xs text-slate-400">
              Recogida
              <select
                className="field-control mt-1 text-sm"
                value={origin}
                onChange={(event) => setOriginId(event.target.value)}
                disabled={!enabled}
              >
                {origins.map((id) => (
                  <option key={id} value={id}>
                    {id} · {formatSoldierCount(
                      availableSoldiers.filter((soldier) => soldier.location_id === id).length,
                    )}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs text-slate-400">
              Torre de destino
              <select
                className="field-control mt-1 text-sm"
                value={destinationId}
                onChange={(event) => setDestinationChoice(event.target.value)}
                disabled={!enabled || towers.length === 0}
              >
                <option value="">Elige una torre…</option>
                {towers.map((tower) => (
                  <option key={tower.id} value={tower.id}>
                    {tower.id} · {tower.free_capacity} espacios libres
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs text-slate-400">
              Helicóptero
              <select
                className="field-control mt-1 text-sm"
                value={helicopterId}
                onChange={(event) => setHelicopterChoice(event.target.value)}
                disabled={!enabled || availableHelicopters.length === 0}
              >
                {availableHelicopters.length === 0 && <option value="">Sin unidades disponibles</option>}
                {availableHelicopters.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.id} · {item.uses_remaining}/{item.max_uses} usos
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
            <span className="flex items-center gap-1.5">
              <Plane size={14} className="text-cyan-300" />
              {helicopter
                ? `${helicopter.speed} u/s · costo ${helicopter.cost} · ${helicopter.uses_remaining} usos`
                : "No hay helicópteros disponibles"}
            </span>
            <span>{chosen.length}/4 soldados</span>
          </div>

          {helicopter && !canAffordFlight && (
            <p role="status" className="rounded-lg border border-amber-400/20 bg-amber-950/30 px-3 py-2 text-xs text-amber-100">
              Presupuesto insuficiente: el vuelo cuesta {helicopter.cost} y hay {state.budget.available} disponibles.
              Reinicia la confrontación o conserva al menos {helicopter.cost} para el transporte aéreo.
            </p>
          )}

          <ul className="flex flex-wrap gap-2">
            {soldiersAtOrigin.map((soldier) => {
              const isChosen = chosen.includes(soldier.id);
              return (
                <li key={soldier.id}>
                  <label
                    className={`flex cursor-pointer items-center gap-1.5 rounded-lg border px-2 py-1 text-xs ${
                      isChosen ? "border-cyan-400 bg-cyan-500/15 text-white" : "border-slate-700 text-slate-300"
                    }`}
                  >
                    <input
                      type="checkbox"
                      className="accent-cyan-400"
                      checked={isChosen}
                      onChange={() =>
                        setSelectedSoldierIds(
                          isChosen ? chosen.filter((id) => id !== soldier.id) : [...chosen, soldier.id],
                        )
                      }
                      disabled={!enabled || (!isChosen && chosen.length >= 4)}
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
            disabled={!enabled || sending || !helicopterId || !destinationId || chosen.length === 0 || !canAffordFlight}
          >
            <Plane size={14} />
            {sending ? "Autorizando vuelo..." : "Autorizar vuelo"}
          </button>
        </div>
      )}

      {state.flights.length > 0 && (
        <div className="mt-4 space-y-2">
          <p role="status" className="rounded-lg border border-cyan-400/20 bg-cyan-950/30 px-3 py-2 text-xs text-cyan-100">
            {state.status === "setup"
              ? "Vuelo autorizado y reservado. El reloj está detenido: pulsa Reproducir para iniciar el despliegue."
              : "Sigue el marcador celeste en el grafo; puedes pausar o avanzar el reloj desde los controles."}
          </p>
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Operaciones aéreas</p>
          {state.flights.map((flight) => (
            <FlightRow
              key={flight.id}
              flight={flight}
              now={state.time}
              soldierNames={soldierNames}
            />
          ))}
        </div>
      )}
    </Panel>
  );
}

function FlightRow({
  flight,
  now,
  soldierNames,
}: {
  flight: FlightState;
  now: number;
  soldierNames: Map<string, string>;
}) {
  const statusLabel = flight.status === "approaching"
    ? "en camino a recoger"
    : flight.status === "returning" ? "regresando a la base" : "distribuyendo";
  const flightNumber = flight.id.slice(flight.id.lastIndexOf("-") + 1);
  const helicopterNumber = flight.helicopter_id.slice(flight.helicopter_id.lastIndexOf("-") + 1);
  return (
    <div className="flight-row">
      <div className="flex items-center justify-between gap-2">
        <span className="flex items-center gap-1.5 font-medium text-slate-100">
          <UnitSprite src={HELICOPTER_SPRITE} alt="Helicóptero" size="sm" />
          Vuelo {flightNumber} · Helicóptero {helicopterNumber}
        </span>
        <span className="text-slate-300">
          {flight.arrival_time === null
            ? statusLabel
            : `${statusLabel} · operación completa en ${formatSeconds(Math.max(0, flight.arrival_time - now))}`}
        </span>
      </div>
      <p className="mt-0.5 text-slate-400">
        {flight.unit_ids.map((id) => soldierNames.get(id) ?? "Soldado").join(", ")} · ruta{" "}
        {flight.route.join(" → ")}
      </p>
      {flight.planned_tower_ids.length > 0 && (
        <p className="text-[11px] text-slate-500">
          Distribución reservada: {flight.planned_tower_ids.join(" → ")}
        </p>
      )}
    </div>
  );
}
