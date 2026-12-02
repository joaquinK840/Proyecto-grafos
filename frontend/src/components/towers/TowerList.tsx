import { formatNumber, formatSeconds } from "../../presentation/formatters";
import type { SelectedTower } from "../../types/towerPlan";
import { Panel } from "../ui/Panel";

interface TowerListProps {
  towers: SelectedTower[];
  step: number;
  focusId: string | null;
  onFocus: (vertexId: string) => void;
}

/**
 * Ranking of the chosen towers in choice order.
 *
 * Each row shows S(p), D_T and C(p) at the moment the tower was chosen;
 * towers not built yet at the current step are drawn as pending. Clicking
 * a row focuses that tower on the canvas.
 *
 * @param props.towers Chosen towers.
 * @param props.step Current step of the player.
 * @param props.focusId Focused tower.
 * @param props.onFocus Called with the clicked tower.
 */
export function TowerList({ towers, step, focusId, onFocus }: TowerListProps) {
  return (
    <Panel title="Torres elegidas" description="En orden de elección. Toca una para enfocarla.">
      {towers.length ? (
        <ol className="space-y-2">
          {towers.map((tower) => (
            <li key={tower.vertex_id}>
              <button
                type="button"
                onClick={() => onFocus(tower.vertex_id)}
                className={`tower-row ${tower.vertex_id === focusId ? "is-focused" : ""} ${
                  tower.order > step ? "is-pending" : ""
                }`}
              >
                <span className="tower-order">{tower.order}</span>
                <span className="min-w-0 flex-1 text-left">
                  <span className="block font-semibold text-slate-100">{tower.vertex_id}</span>
                  <span className="block text-xs text-slate-400">
                    C {formatNumber(tower.new_coverage_length)} · D_T {formatSeconds(tower.tree_distance)} ·{" "}
                    {tower.new_corridor_ids.length} corredor(es) nuevos
                  </span>
                </span>
                <span className="text-right">
                  <span className="block text-sm font-semibold text-fuchsia-200">
                    {formatNumber(tower.score)}
                  </span>
                  <span className="block text-[11px] text-slate-500">
                    {tower.order > step ? "pendiente" : "S(p)"}
                  </span>
                </span>
              </button>
            </li>
          ))}
        </ol>
      ) : (
        <p className="text-sm text-slate-400">
          Ningún candidato del árbol vigila corredores: no se eligió ninguna torre.
        </p>
      )}
    </Panel>
  );
}
