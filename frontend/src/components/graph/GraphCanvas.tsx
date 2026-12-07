import { useMemo, useRef, type KeyboardEvent } from "react";
import { useElementSize } from "../../hooks/useElementSize";
import { linkClassName, nodeClassName } from "../../presentation/canvasClasses";
import { createProjection } from "../../presentation/canvasLayout";
import type { CanvasCircle, CanvasLink, CanvasNode, NodeSize } from "../../types/graphView";

const PADDING = 56;
const NODE_RADIUS: Record<NodeSize, number> = { small: 7, normal: 14, large: 19 };

interface GraphCanvasProps {
  nodes: CanvasNode[];
  links: CanvasLink[];
  circles?: CanvasCircle[];
  selectedId: string | null;
  showLabels: boolean;
  onSelect: (nodeId: string) => void;
  /**
   * Points that define the drawing scale. Two canvases that receive the
   * same extent place every shared vertex at the same spot. Defaults to the
   * nodes of this canvas.
   */
  extent?: { x: number; y: number }[];
  /** Tailwind height class of the drawing area. */
  heightClass?: string;
}

/**
 * Draw an undirected graph scene at the real coordinates of its vertices.
 *
 * It is scene-agnostic: colors and states come from the `tone`, `emphasis`,
 * `size` and `dimmed` fields of the scene (CSS classes), so the same
 * component draws GE, GM, the spanning tree and the tower planning.
 *
 * @param props.nodes Vertices (with optional sublabel, badge and sprite
 *        `icon`, drawn over the circle and slightly larger than it).
 * @param props.links Edges (with tone and emphasis); a `pinLabel` edge
 *        always shows its label, in alert color when unavailable.
 * @param props.circles Circles in scenario units (surveillance radii).
 * @param props.selectedId Node drawn as selected.
 * @param props.showLabels Whether to draw the edge labels.
 * @param props.onSelect Called with the id of a clicked / activated node.
 * @param props.extent Points that fix the scale (see above).
 * @param props.heightClass Height of the drawing area.
 */
export function GraphCanvas({
  nodes,
  links,
  circles = [],
  selectedId,
  showLabels,
  onSelect,
  extent,
  heightClass = "h-[30rem]",
}: GraphCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const { width, height } = useElementSize(containerRef);

  const projection = useMemo(
    () => createProjection(extent ?? nodes, width, height, PADDING),
    [extent, nodes, width, height],
  );
  const positions = useMemo(
    () => new Map(nodes.map((node) => [node.id, projection.toScreen(node.x, node.y)])),
    [nodes, projection],
  );

  /**
   * Activate a node with Enter or Space (keyboard accessibility).
   *
   * @param event Keyboard event on the node.
   * @param nodeId Node that received the event.
   */
  function handleKeyDown(event: KeyboardEvent<SVGGElement>, nodeId: string) {
    if (event.key !== "Enter" && event.key !== " ") return;
    event.preventDefault();
    onSelect(nodeId);
  }

  return (
    <div ref={containerRef} className={`graph-grid ${heightClass} w-full overflow-hidden rounded-xl`}>
      {width > 0 && height > 0 && (
        <svg
          viewBox={`0 0 ${width} ${height}`}
          className="h-full w-full"
          role="group"
          aria-label="Grafo dibujado en sus coordenadas. Selecciona un vértice para ver sus detalles."
        >
          <g>
            {circles.map((circle) => {
              const center = projection.toScreen(circle.x, circle.y);
              return (
                <circle
                  key={`circle-${circle.id}`}
                  className={`surveillance-circle ${circle.active ? "is-active" : ""}`}
                  cx={center.x}
                  cy={center.y}
                  r={circle.radius * projection.scale}
                />
              );
            })}
          </g>

          <g>
            {links.map((link) => {
              const from = positions.get(link.source);
              const to = positions.get(link.target);
              if (!from || !to) return null;
              return (
                <g key={link.id}>
                  <line
                    className={linkClassName(link.tone, link.emphasis, link.available)}
                    x1={from.x}
                    y1={from.y}
                    x2={to.x}
                    y2={to.y}
                  >
                    <title>{link.label ? `${link.id}: ${link.label}` : link.id}</title>
                  </line>
                  {link.label && (link.pinLabel || (showLabels && link.emphasis !== "dimmed")) && (
                    <text
                      className={`graph-link-label ${link.pinLabel && !link.available ? "is-alert" : ""}`}
                      x={(from.x + to.x) / 2}
                      y={(from.y + to.y) / 2 - 6}
                      textAnchor="middle"
                    >
                      {link.label}
                    </text>
                  )}
                </g>
              );
            })}
          </g>

          <g>
            {nodes.map((node) => {
              const point = positions.get(node.id);
              if (!point) return null;
              const radius = NODE_RADIUS[node.size ?? "normal"];
              const isSelected = node.id === selectedId;
              return (
                <g
                  key={node.id}
                  className={`${nodeClassName(node.tone, { selected: isSelected, dimmed: node.dimmed, suggested: node.suggested })} size-${node.size ?? "normal"}`}
                  transform={`translate(${point.x},${point.y})`}
                  role="button"
                  tabIndex={0}
                  aria-label={`Seleccionar ${node.tooltip}`}
                  aria-pressed={isSelected}
                  onClick={() => onSelect(node.id)}
                  onKeyDown={(event) => handleKeyDown(event, node.id)}
                >
                  <title>{node.tooltip}</title>
                  <circle r={radius} />
                  {node.icon && (
                    <image
                      className="graph-node-icon"
                      href={node.icon}
                      x={-radius * 1.6}
                      y={-radius * 1.6}
                      width={radius * 3.2}
                      height={radius * 3.2}
                      preserveAspectRatio="xMidYMid meet"
                    />
                  )}
                  <text className="graph-node-label" y={radius + 12}>
                    {node.label}
                  </text>
                  {node.sublabel && (
                    <text className="graph-node-sublabel" y={radius + 25}>
                      {node.sublabel}
                    </text>
                  )}
                  {node.badge !== undefined && (
                    <g className="graph-node-order" transform={`translate(${radius},${-radius})`}>
                      <circle r={9} />
                      <text>{node.badge}</text>
                    </g>
                  )}
                </g>
              );
            })}
          </g>
        </svg>
      )}
    </div>
  );
}
