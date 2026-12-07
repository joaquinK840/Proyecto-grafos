const numberFormat = new Intl.NumberFormat("es-CO", { maximumFractionDigits: 2 });

/**
 * Format a number with at most two decimals using the Spanish locale.
 *
 * @param value Number to format.
 * @returns For example `2,5`.
 */
export function formatNumber(value: number): string {
  return numberFormat.format(value);
}

/**
 * Format a ratio as a percentage.
 *
 * @param ratio Value between 0 and 1.
 * @returns For example `75 %`.
 */
export function formatPercent(ratio: number): string {
  return `${formatNumber(ratio * 100)} %`;
}

/**
 * Format a duration in seconds, or a dash when it does not apply.
 *
 * @param seconds Duration, or `null` when the transport is not allowed.
 * @returns For example `2,5 s` or `—`.
 */
export function formatSeconds(seconds: number | null): string {
  return seconds === null ? "—" : `${formatNumber(seconds)} s`;
}

/**
 * Format a pair of coordinates.
 *
 * @param x Horizontal coordinate.
 * @param y Vertical coordinate.
 * @returns For example `(1, 2,5)`.
 */
export function formatCoordinates(x: number, y: number): string {
  return `(${formatNumber(x)}, ${formatNumber(y)})`;
}

/**
 * Format logical seconds as a clock.
 *
 * @param seconds Elapsed time (negative values count as 0).
 * @returns Whole minutes and seconds, for example `02:05`; minutes keep
 *   growing past an hour (`75:00`).
 */
export function formatClock(seconds: number): string {
  const total = Math.max(0, Math.floor(seconds));
  const minutes = Math.floor(total / 60);
  return `${String(minutes).padStart(2, "0")}:${String(total % 60).padStart(2, "0")}`;
}

/**
 * Format the time left until an instant of the logical clock.
 *
 * @param target Instant that is awaited (arrival, rebuild...).
 * @param now Current logical time.
 * @returns The remaining seconds, never negative; for example `3,5 s`.
 */
export function formatCountdown(target: number, now: number): string {
  return formatSeconds(Math.max(0, target - now));
}

/**
 * Format a route or a sequence of vertex ids.
 *
 * @param ids Vertex ids in order.
 * @returns For example `B → P1 → T2`.
 */
export function formatRoute(ids: readonly string[]): string {
  return ids.join(" → ");
}

/**
 * Take the sequence number of a generated id.
 *
 * @param id Id such as `flight-03` or `helicopter-01`.
 * @returns The part after the last dash (`03`), or the id itself when it has none.
 */
export function sequenceNumber(id: string): string {
  const separator = id.lastIndexOf("-");
  return separator < 0 ? id : id.slice(separator + 1);
}
