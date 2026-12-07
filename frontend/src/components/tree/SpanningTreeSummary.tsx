import { Footprints, Bike } from "lucide-react";
import { formatNumber, formatSeconds, formatRoute } from "../../presentation/formatters";
import { treePath } from "../../presentation/treePath";
import type { TravelMode } from "../../types/simulation";
import type { SpanningTree } from "../../types/spanningTree";
import { Notice } from "../ui/Notice";
import { Panel } from "../ui/Panel";

interface SpanningTreeSummaryProps {
  tree: SpanningTree | null;
  mode: TravelMode;
  onModeChange: (mode: TravelMode) => void;
  selectedId: string | null;
  onSelect: (vertexId: string) => void;
  isLoading: boolean;
  error: string | null;
}

const MODES: { mode: TravelMode; label: string; icon: typeof Footprints }[] = [
  { mode: "foot", label: "A pie", icon: Footprints },
  { mode: "moto", label: "En moto", icon: Bike },
];

/**
 * Panel with the data of the minimum spanning tree T_E.
 *
 * Lets the user switch the weight (foot / motorcycle), shows the total
 * weight, the path from the base to the selected vertex and D_T(B, p) of
 * every reachable vertex as clickable bars, plus the vertices outside the
 * base's component.
 *
 * @param props.tree Tree returned by the API (null while loading).
 * @param props.mode Current weight.
 * @param props.onModeChange Called with the new weight.
 * @param props.selectedId Vertex whose path is shown.
 * @param props.onSelect Called when a vertex of the list is clicked.
 * @param props.isLoading / props.error State of the request.
 */
export function SpanningTreeSummary({
  tree,
  mode,
  onModeChange,
  selectedId,
  onSelect,
  isLoading,
  error,
}: SpanningTreeSummaryProps) {
  const path = tree && selectedId ? treePath(tree, selectedId) : null;
  const ranking = tree
    ? [...tree.vertex_ids].sort((a, b) => tree.distances[a] - tree.distances[b])
    : [];
  const maxDistance = tree ? Math.max(...Object.values(tree.distances), 1) : 1;

  return (
    <Panel
      title="Árbol de expansión mínima T_E"
      description="Prim desde la base. Desempate: menor peso y luego menor id de arista."
    >
      <div className="space-y-4">
        <div role="radiogroup" aria-label="Peso del árbol" className="segmented">
          {MODES.map(({ mode: option, label, icon: Icon }) => (
            <button
              key={option}
              type="button"
              role="radio"
              aria-checked={mode === option}
              onClick={() => onModeChange(option)}
              className={`segmented-option ${mode === option ? "is-active" : ""}`}
            >
              <Icon size={14} />
              {label}
            </button>
          ))}
        </div>

        {error && <Notice tone="error">{error}</Notice>}
        {isLoading && !tree && <p className="text-sm text-slate-400">Calculando árbol…</p>}

        {tree && (
          <>
            <dl className="grid grid-cols-3 gap-3">
              <Metric label="Peso total" value={formatSeconds(tree.total_weight)} />
              <Metric label="En el árbol" value={formatNumber(tree.vertex_ids.length)} />
              <Metric label="Fuera" value={formatNumber(tree.unreachable_vertex_ids.length)} />
            </dl>

            <div className="rounded-xl border border-slate-800 p-3 text-sm">
              {path && path.vertexIds.length ? (
                <>
                  <p className="text-xs uppercase tracking-wider text-slate-400">
                    Camino base → {selectedId}
                  </p>
                  <p className="mt-1 font-medium text-fuchsia-200">{formatRoute(path.vertexIds)}</p>
                  <p className="mt-1 text-xs text-slate-400">
                    D_T(B, {selectedId}) = {formatSeconds(tree.distances[selectedId ?? ""])}
                  </p>
                </>
              ) : (
                <p className="text-slate-400">
                  {selectedId
                    ? `${selectedId} no es alcanzable desde la base con este peso.`
                    : "Selecciona un vértice para ver su camino desde la base."}
                </p>
              )}
            </div>

            <div>
              <p className="mb-2 text-xs uppercase tracking-wider text-slate-400">
                Distancia sobre el árbol D_T(B, p)
              </p>
              <ul className="space-y-1.5">
                {ranking.map((vertexId) => (
                  <li key={vertexId}>
                    <button
                      type="button"
                      onClick={() => onSelect(vertexId)}
                      className={`distance-row ${vertexId === selectedId ? "is-selected" : ""}`}
                    >
                      <span className="w-14 shrink-0 truncate text-left font-medium text-slate-100">
                        {vertexId}
                      </span>
                      <span className="distance-bar">
                        <span style={{ width: `${(tree.distances[vertexId] / maxDistance) * 100}%` }} />
                      </span>
                      <span className="w-16 shrink-0 text-right text-xs text-slate-400">
                        {formatSeconds(tree.distances[vertexId])}
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
            </div>

            {tree.unreachable_vertex_ids.length > 0 && (
              <div>
                <p className="mb-2 text-xs uppercase tracking-wider text-slate-400">
                  Fuera de la componente (no pueden ser torres)
                </p>
                <div className="flex flex-wrap gap-2">
                  {tree.unreachable_vertex_ids.map((vertexId) => (
                    <span key={vertexId} className="chip">
                      {vertexId}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </Panel>
  );
}

/**
 * Small label/value box.
 *
 * @param props.label Metric name.
 * @param props.value Metric value.
 */
function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-slate-800 p-3">
      <dt className="text-xs text-slate-400">{label}</dt>
      <dd className="mt-1 text-sm font-semibold text-slate-100">{value}</dd>
    </div>
  );
}
