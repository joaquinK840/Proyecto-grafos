import { formatSoldierCount } from "../../presentation/soldierCatalog";

interface OriginSelectProps {
  /** Field caption ("Origen", "Recogida"...). */
  label: string;
  /** Positions with orderable soldiers. */
  origins: string[];
  /** Chosen origin. */
  value: string;
  /** Number of orderable soldiers at a position. */
  countAt: (positionId: string) => number;
  /** Change the origin. */
  onChange: (id: string) => void;
  disabled: boolean;
}

/**
 * Origin picker of an order form: every position with soldiers and how many wait there.
 *
 * @param props.label Field caption.
 * @param props.origins Positions to offer.
 * @param props.value Chosen position.
 * @param props.countAt Soldiers waiting at a position.
 * @param props.onChange Called with the new position.
 * @param props.disabled Whether orders are blocked.
 */
export function OriginSelect({ label, origins, value, countAt, onChange, disabled }: OriginSelectProps) {
  return (
    <label className="text-xs text-slate-400">
      {label}
      <select
        className="field-control mt-1 text-sm"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        disabled={disabled}
      >
        {origins.map((id) => (
          <option key={id} value={id}>
            {id} · {formatSoldierCount(countAt(id))}
          </option>
        ))}
      </select>
    </label>
  );
}