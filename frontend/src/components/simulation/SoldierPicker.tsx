import { formatSoldierName } from "../../presentation/soldierCatalog";
import { SOLDIER_SPRITES } from "../../presentation/unitSprites";
import type { RosterSoldier } from "../../types/simulation";
import { UnitSprite } from "../ui/UnitSprite";

/** Highlight color of a chosen soldier: indigo for ground orders, cyan for flights. */
const TONES = {
  indigo: { chosen: "border-indigo-400 bg-indigo-500/20 text-white", accent: "accent-indigo-500" },
  cyan: { chosen: "border-cyan-400 bg-cyan-500/15 text-white", accent: "accent-cyan-400" },
};

interface SoldierPickerProps {
  /** Soldiers that can be chosen. */
  soldiers: RosterSoldier[];
  /** Ids already chosen. */
  chosen: string[];
  /** Maximum soldiers of the operation. */
  capacity: number;
  /** Add or remove a soldier. */
  onToggle: (soldierId: string) => void;
  enabled: boolean;
  tone: keyof typeof TONES;
}

/**
 * Checkbox list of soldiers with their sprite; blocks new choices once the capacity is full.
 *
 * @param props.soldiers Soldiers to show.
 * @param props.chosen Chosen ids.
 * @param props.capacity Limit of the operation.
 * @param props.onToggle Called with the clicked soldier id.
 * @param props.enabled Whether orders are allowed.
 * @param props.tone Highlight color.
 */
export function SoldierPicker({ soldiers, chosen, capacity, onToggle, enabled, tone }: SoldierPickerProps) {
  const colors = TONES[tone];
  return (
    <ul className="flex flex-wrap gap-2">
      {soldiers.map((soldier) => {
        const isChosen = chosen.includes(soldier.id);
        return (
          <li key={soldier.id}>
            <label
              className={`flex cursor-pointer items-center gap-1.5 rounded-lg border px-2 py-1 text-xs ${
                isChosen ? colors.chosen : "border-slate-700 text-slate-300"
              }`}
            >
              <input
                type="checkbox"
                className={colors.accent}
                checked={isChosen}
                onChange={() => onToggle(soldier.id)}
                disabled={!enabled || (!isChosen && chosen.length >= capacity)}
              />
              <UnitSprite src={SOLDIER_SPRITES[soldier.type]} alt="" size="sm" />
              {formatSoldierName(soldier.type, soldier.id)}
            </label>
          </li>
        );
      })}
    </ul>
  );
}