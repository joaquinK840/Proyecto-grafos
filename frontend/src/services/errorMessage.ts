/**
 * Text to show for a failed request or action.
 *
 * @param cause Whatever was thrown (an `Error` from `httpClient` carries the backend reason).
 * @param fallback Spanish message when the cause has no text.
 * @returns The error message, or the fallback.
 */
export function errorMessage(cause: unknown, fallback: string): string {
  return cause instanceof Error ? cause.message : fallback;
}