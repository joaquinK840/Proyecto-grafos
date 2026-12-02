/** Point in screen (SVG) pixels. */
export interface ScreenPoint {
  x: number;
  y: number;
}

/** Mapping from scenario coordinates to SVG pixels. */
export interface Projection {
  /** Convert a scenario point to screen pixels. */
  toScreen: (x: number, y: number) => ScreenPoint;
  /** Pixels per scenario unit (to draw distances such as radii). */
  scale: number;
}

/**
 * Build the projection of scenario coordinates onto an SVG area.
 *
 * Both graphs share the same plane, so vertices are drawn at their real
 * coordinates instead of using a force layout.
 *
 * @param points Points that must fit in the area (usually every node, or
 *        a wider set so two canvases share the same scale).
 * @param width Width of the drawing area in pixels.
 * @param height Height of the drawing area in pixels.
 * @param padding Free margin left on every side, in pixels.
 * @returns The projection function and its scale.
 *
 * How it works: one scale factor is used for both axes (distances, angles
 * and circles are preserved), the drawing is centered, and the Y axis is
 * flipped because in the scenario Y grows upwards but in SVG it grows
 * downwards. A degenerate range (all points on a line) is treated as 1.
 */
export function createProjection(
  points: { x: number; y: number }[],
  width: number,
  height: number,
  padding: number,
): Projection {
  if (points.length === 0) {
    return { toScreen: () => ({ x: width / 2, y: height / 2 }), scale: 1 };
  }

  const xs = points.map((point) => point.x);
  const ys = points.map((point) => point.y);
  const minX = Math.min(...xs);
  const minY = Math.min(...ys);
  const rangeX = Math.max(...xs) - minX || 1;
  const rangeY = Math.max(...ys) - minY || 1;

  const usableWidth = Math.max(width - 2 * padding, 1);
  const usableHeight = Math.max(height - 2 * padding, 1);
  const scale = Math.min(usableWidth / rangeX, usableHeight / rangeY);
  const offsetX = (width - rangeX * scale) / 2;
  const offsetY = (height - rangeY * scale) / 2;

  return {
    toScreen: (x, y) => ({
      x: offsetX + (x - minX) * scale,
      y: height - (offsetY + (y - minY) * scale),
    }),
    scale,
  };
}
