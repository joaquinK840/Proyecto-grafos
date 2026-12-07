import { useState } from "react";
import { Plane } from "lucide-react";
import { useSoldierSelection } from "../../hooks/useSoldierSelection";
import { HELICOPTER_CAPACITY } from "../../presentation/flightStatus";
import type { FlightOrder } from "../../services/simulationApi";
import type { SimulationState } from "../../types/simulation";
import { Panel } from "../ui/Panel";
import { FlightList } from "./FlightList";
import { OriginSelect } from "./OriginSelect";
import { SoldierPicker } from "./SoldierPicker";

interface FlightOrderPanelProps {
  state: SimulationState;
  /** False once the confrontation ended. */
  enabled: boolean;
  /** Send the order; resolves to true when the backend accepted it. */
  onOrder: (order: FlightOrder) => Promise<boolean>;
}

/**
 * Helicopter flight orders (point 9) and the list of active operations.
 *
 * The user picks the pickup position, up to 4 soldiers waiting there, the
 * destination tower and an available helicopter. The backend computes the
 * distribution of the surplus over other towers and answers with the
 * reason when it rejects the order. The origin and soldier choice is shared
 * with the ground form (``useSoldierSelection``).
 *
 * @param props.state Current confrontation (soldiers, towers, helicopters and flights).
 * @param props.enabled Whether orders are still allowed.
 * @param props.onOrder Send an order.
 */
export function FlightOrderPanel({ state, enabled, onOrder }: FlightOrderPanelProps) {
  const selection = useSoldierSelection(state, HELICOPTER_CAPACITY);
  const { originId, chosen } = selection;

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
  const [sending, setSending] = useState(false);

  /** Send the order (once at a time) and clear the soldier selection when accepted. */
  async function submit() {
    if (!helicopterId || !originId || !destinationId || chosen.length === 0) return;
    setSending(true);
    try {
      const accepted = await onOrder({ helicopterId, originId, destinationId, soldierIds: chosen });
      if (accepted) selection.clear();
    } finally {
      setSending(false);
    }
  }

  return (
    <Panel
      title="Transporte aéreo"
      description="Autoriza hasta 4 soldados. El helicóptero vuela vacío a recogerlos, distribuye excedentes y regresa; pulsa Reproducir para ver el movimiento."
    >
      {selection.origins.length === 0 ? (
        <p className="text-sm text-slate-400">No hay soldados disponibles para recoger.</p>
      ) : (
        <div className="space-y-3">
          <div className="grid gap-2 sm:grid-cols-3">
            <OriginSelect
              label="Recogida"
              origins={selection.origins}
              value={originId}
              countAt={selection.countAt}
              onChange={selection.setOriginId}
              disabled={!enabled}
            />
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
            <span>
              {chosen.length}/{HELICOPTER_CAPACITY} soldados
            </span>
          </div>

          {helicopter && !canAffordFlight && (
            <p role="status" className="rounded-lg border border-amber-400/20 bg-amber-950/30 px-3 py-2 text-xs text-amber-100">
              Presupuesto insuficiente: el vuelo cuesta {helicopter.cost} y hay {state.budget.available} disponibles.
              Reinicia la confrontación o conserva al menos {helicopter.cost} para el transporte aéreo.
            </p>
          )}

          <SoldierPicker
            soldiers={selection.atOrigin}
            chosen={chosen}
            capacity={HELICOPTER_CAPACITY}
            onToggle={selection.toggle}
            enabled={enabled}
            tone="cyan"
          />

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

      <FlightList state={state} />
    </Panel>
  );
}
