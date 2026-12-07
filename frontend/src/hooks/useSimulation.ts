import { useCallback, useEffect, useRef, useState } from "react";
import { simulationApi, type FlightOrder, type TransportOrder } from "../services/simulationApi";
import type { ScenarioSummary } from "../types/scenario";
import type { LogEntry, SimulationState, SoldierType } from "../types/simulation";
import { errorMessage } from "../services/errorMessage";

/** Real milliseconds between two automatic advances while playing. */
const FRAME_MS = 250;
/** Maximum log entries kept in memory by the interface. */
const MAX_LOG = 400;

/**
 * State and actions of the confrontation (logical clock, point 11).
 *
 * When it mounts (or a different scenario is loaded) it recovers the
 * confrontation stored in the backend and only creates a new one when there
 * is none for that scenario, so switching tabs or refreshing never wipes a
 * running game. The scenario is compared by content, not by object. While
 * playing, every 250 real milliseconds it asks the backend to advance
 * 0.25 × speed logical seconds, so the logical clock never depends on how
 * often the interface draws. Requests never overlap: a frame is skipped
 * while the previous advance is still on its way.
 *
 * @param summary Loaded scenario (a new one restarts the confrontation).
 * @returns The state, the accumulated log, the towers and soldiers that
 *          attacked in the last advance, playback controls and the actions.
 */
export function useSimulation(summary: ScenarioSummary | null) {
  const [state, setState] = useState<SimulationState | null>(null);
  const [log, setLog] = useState<LogEntry[]>([]);
  const [attackingTowers, setAttackingTowers] = useState<string[]>([]);
  const [attackingSoldiers, setAttackingSoldiers] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [isBusy, setIsBusy] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const inFlight = useRef(false);

  /**
   * Run an action that returns a new state and store it.
   *
   * @param action Request to perform.
   * @param mode "replace" keeps the backend recent log; "append" adds the
   *        entries of the last advance to the accumulated log.
   */
  const apply = useCallback(
    async (action: () => Promise<SimulationState>, mode: "replace" | "append") => {
      setIsBusy(true);
      setError(null);
      try {
        const next = await action();
        setState(next);
        setLog((previous) =>
          mode === "replace" ? next.recent_log : [...previous, ...next.new_log].slice(-MAX_LOG),
        );
        const attacks = next.new_log.filter((entry) => entry.kind === "attack");
        setAttackingTowers(attacks.map((entry) => String(entry.data.tower_id)));
        setAttackingSoldiers(attacks.map((entry) => String(entry.data.soldier_id)));
        if (next.status !== "running") setIsPlaying(false);
      } catch (cause) {
        setIsPlaying(false);
        setError(errorMessage(cause, "No se pudo completar la acción."));
      } finally {
        setIsBusy(false);
      }
    },
    [],
  );

  const reset = useCallback(() => {
    setIsPlaying(false);
    return apply(() => simulationApi.create(), "replace");
  }, [apply]);

  const scenarioKey = summary ? JSON.stringify(summary) : null;

  useEffect(() => {
    if (!scenarioKey) {
      setState(null);
      setLog([]);
      return;
    }
    setIsPlaying(false);
    void apply(async () => (await simulationApi.getCurrent()) ?? simulationApi.create(), "replace");
  }, [scenarioKey, apply]);

  const advance = useCallback(
    async (seconds: number) => {
      if (inFlight.current) return;
      inFlight.current = true;
      try {
        await apply(() => simulationApi.advance(seconds), "append");
      } finally {
        inFlight.current = false;
      }
    },
    [apply],
  );

  useEffect(() => {
    if (!isPlaying) return;
    const timer = window.setInterval(() => {
      void advance((FRAME_MS / 1000) * speed);
    }, FRAME_MS);
    return () => window.clearInterval(timer);
  }, [isPlaying, speed, advance]);

  /** Start the clock (if needed) and play, or pause. */
  const togglePlay = useCallback(async () => {
    if (isPlaying) {
      setIsPlaying(false);
      return;
    }
    if (state?.status === "setup") await apply(() => simulationApi.start(), "replace");
    setIsPlaying(true);
  }, [apply, isPlaying, state]);

  return {
    state,
    log,
    attackingTowers,
    attackingSoldiers,
    error,
    isBusy,
    isPlaying,
    speed,
    setSpeed,
    reset,
    togglePlay,
    start: () => apply(() => simulationApi.start(), "replace"),
    step: (seconds: number) => advance(seconds),
    /** Buy a soldier; its entry is appended to the accumulated log. */
    recruit: (soldierType: SoldierType) => apply(() => simulationApi.recruit(soldierType), "append"),
    /** Buy an engineer; the purchase (and a crew dispatch, if any) is appended to the log. */
    recruitEngineer: () => apply(() => simulationApi.recruitEngineer(), "append"),
    /** Buy a helicopter configured by the current scenario. */
    recruitHelicopter: () => apply(() => simulationApi.recruitHelicopter(), "append"),
    /** Build (and pay) a tower on a GE candidate; the entry is appended to the log. */
    buildTower: (vertexId: string) => apply(() => simulationApi.buildTower(vertexId), "append"),
    /**
     * Order a ground transport.
     *
     * @returns True when the backend accepted it (so the form can reset).
     */
    orderTransport: async (order: TransportOrder) => {
      let accepted = false;
      await apply(async () => {
        const next = await simulationApi.orderTransport(order);
        accepted = true;
        return next;
      }, "append");
      return accepted;
    },
    /** Order an aircraft flight. */
    orderFlight: async (order: FlightOrder) => {
      let accepted = false;
      await apply(async () => {
        const next = await simulationApi.orderFlight(order);
        accepted = true;
        return next;
      }, "append");
      return accepted;
    },
  };
}
