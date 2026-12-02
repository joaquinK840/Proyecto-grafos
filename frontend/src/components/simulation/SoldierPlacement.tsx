import { useState } from "react";
import { Trash2, UserPlus } from "lucide-react";
import { formatNumber } from "../../presentation/formatters";
import type { SoldierType, TowerState } from "../../types/simulation";
import { Panel } from "../ui/Panel";

const SOLDIER_OPTIONS: { type: SoldierType; label: string }[] = [
  { type: "infantry", label: "Infantería (10 daño · 1/s · alcance 5)" },
  { type: "sniper", label: "Francotirador (50 · 0,5/s · 20)" },
  { type: "artillery", label: "Artillero (100 a todas · 0,2/s · 15)" },
];

const SOLDIER_LABELS: Record<SoldierType, string> = {
  infantry: "Infantería",
  sniper: "Francotirador",
  artillery: "Artillero",
};

interface SoldierPlacementProps {
  towers: TowerState[];
  /** Only allowed before the clock starts. */
  enabled: boolean;
  onPlace: (towerId: string, soldierType: SoldierType) => void;
  onRemove: (soldierId: string) => void;
}

/**
 * Provisional placement of soldiers directly in the towers.
 *
 * Agreed for testing the attack (point 5) and the convoy (point 6) before
 * the transport (point 7) exists: free and instantaneous, only in setup.
 *
 * @param props.towers Built towers with their soldiers.
 * @param props.enabled Whether the confrontation is still in setup.
 * @param props.onPlace Place a soldier of a type in a tower.
 * @param props.onRemove Remove a soldier.
 */
export function SoldierPlacement({ towers, enabled, onPlace, onRemove }: SoldierPlacementProps) {
  const [towerId, setTowerId] = useState("");
  const [soldierType, setSoldierType] = useState<SoldierType>("infantry");
  const selectedTower = towers.find((tower) => tower.id === towerId) ?? towers[0];

  return (
    <Panel
      title="Soldados en torres"
      description="Colocación provisional y gratuita para probar el combate (hasta implementar el traslado del punto 7)."
    >
      <div className="space-y-3">
        <div className="grid gap-2 sm:grid-cols-[1fr_1.6fr_auto]">
          <select
            className="field-control text-sm"
            value={selectedTower?.id ?? ""}
            onChange={(event) => setTowerId(event.target.value)}
            disabled={!enabled || towers.length === 0}
            aria-label="Torre"
          >
            {towers.map((tower) => (
              <option key={tower.id} value={tower.id}>
                {tower.id} ({tower.soldiers.length}/3)
              </option>
            ))}
          </select>
          <select
            className="field-control text-sm"
            value={soldierType}
            onChange={(event) => setSoldierType(event.target.value as SoldierType)}
            disabled={!enabled}
            aria-label="Tipo de soldado"
          >
            {SOLDIER_OPTIONS.map((option) => (
              <option key={option.type} value={option.type}>
                {option.label}
              </option>
            ))}
          </select>
          <button
            type="button"
            className="button-primary gap-2 text-sm"
            onClick={() => selectedTower && onPlace(selectedTower.id, soldierType)}
            disabled={!enabled || !selectedTower || selectedTower.free_capacity === 0}
          >
            <UserPlus size={15} />
            Colocar
          </button>
        </div>
        {!enabled && (
          <p className="text-xs text-slate-500">La partida ya empezó: reinicia para cambiar los soldados.</p>
        )}

        <ul className="space-y-2">
          {towers.map((tower) => (
            <li key={tower.id} className="edge-row">
              <div className="flex items-center justify-between">
                <span className="font-medium text-slate-100">
                  {tower.id} <span className="text-xs text-slate-400">· z {formatNumber(tower.height)}</span>
                </span>
                <span className="text-xs text-slate-400">{tower.soldiers.length}/3</span>
              </div>
              {tower.soldiers.length ? (
                <ul className="mt-1 space-y-1">
                  {tower.soldiers.map((soldier) => (
                    <li key={soldier.id} className="flex items-center justify-between text-xs text-slate-300">
                      <span>
                        {SOLDIER_LABELS[soldier.type]} {soldier.id} · R_ef {formatNumber(soldier.effective_range)}
                      </span>
                      {enabled && (
                        <button
                          type="button"
                          className="text-slate-400 hover:text-rose-300"
                          onClick={() => onRemove(soldier.id)}
                          aria-label={`Quitar ${soldier.id}`}
                        >
                          <Trash2 size={13} />
                        </button>
                      )}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="mt-1 text-xs text-slate-500">Sin soldados.</p>
              )}
            </li>
          ))}
        </ul>
      </div>
    </Panel>
  );
}
