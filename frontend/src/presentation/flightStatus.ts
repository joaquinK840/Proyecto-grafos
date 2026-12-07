import type { FlightState } from "../types/simulation";

/** Spanish description of every flight phase, long (panels) and short (map tooltip). */
export const FLIGHT_STATUS_LABELS: Record<FlightState["status"], { long: string; short: string }> = {
  approaching: { long: "en camino a recoger", short: "recogida" },
  in_flight: { long: "distribuyendo", short: "despliegue" },
  returning: { long: "regresando a la base", short: "retorno" },
};

/** Soldiers one helicopter operation can carry (point 9). */
export const HELICOPTER_CAPACITY = 4;