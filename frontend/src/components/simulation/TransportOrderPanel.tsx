import { useState } from "react";
import { Bike, Footprints, Send } from "lucide-react";
import { useSoldierSelection } from "../../hooks/useSoldierSelection";
import { TRAVEL_MODE_CAPACITY, TRAVEL_MODE_LABELS } from "../../presentation/soldierCatalog";
import type { TransportOrder } from "../../services/simulationApi";
import type { SimulationState, TravelMode } from "../../types/simulation";
import { Panel } from "../ui/Panel";
import { OriginSelect } from "./OriginSelect";
import { SoldierPicker } from "./SoldierPicker";
import { TripList } from "./TripList";

interface TransportOrderPanelProps {
  state: SimulationState;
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
 * they go (only built towers, with their free places counting reservations;
 * the backend rejects any other destination) and the mode. The backend runs every check of point 7 and
 * answers with the reason when it rejects the order; the form only helps
 * to build valid requests. The origin and soldier choice is shared with
 * the flight form (``useSoldierSelection``).
 *
 * @param props.state Current confrontation (soldiers, towers and trips).
 * @param props.enabled Whether orders are still allowed.
 * @param props.onOrder Send an order.
 */
export function TransportOrderPanel({ state, enabled, onOrder }: TransportOrderPanelProps) {
  const [destinationChoice, setDestinationChoice] = useState("");
  const [mode, setMode] = useState<TravelMode>("moto");
  const capacity = TRAVEL_MODE_CAPACITY[mode];
  const selection = useSoldierSelection(state, capacity);
  const { originId, chosen } = selection;

  const destinations = state.towers.filter((tower) => tower.id !== originId);
  const destinationId = destinations.some((tower) => tower.id === destinationChoice)
    ? destinationChoice
    : "";

  /** Send the order and clear the soldier selection when accepted. */
  async function submit() {
    const accepted = await onOrder({ originId, destinationId, mode, soldierIds: chosen });
    if (accepted) selection.clear();
  }

  return (
    <Panel
      title="Traslado terrestre"
      description="Solo hacia torres construidas. A pie viaja 1 soldado por operación; en moto, 1 o 2 juntos. Mientras viajan no atacan."
    >
      {selection.origins.length === 0 ? (
        <p className="text-sm text-slate-400">Compra soldados: aparecerán en la base listos para trasladarse.</p>
      ) : (
        <div className="space-y-3">
          <div className="grid gap-2 sm:grid-cols-2">
            <OriginSelect
              label="Origen"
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
                disabled={!enabled || destinations.length === 0}
              >
                <option value="">{destinations.length ? "Elige una torre…" : "No hay torres construidas"}</option>
                {destinations.map((tower) => (
                  <option key={tower.id} value={tower.id} disabled={tower.free_capacity === 0}>
                    {tower.id} · {tower.free_capacity} {tower.free_capacity === 1 ? "lugar libre" : "lugares libres"}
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

          <SoldierPicker
            soldiers={selection.atOrigin}
            chosen={chosen}
            capacity={capacity}
            onToggle={selection.toggle}
            enabled={enabled}
            tone="indigo"
          />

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

      <TripList state={state} />
    </Panel>
  );
}

