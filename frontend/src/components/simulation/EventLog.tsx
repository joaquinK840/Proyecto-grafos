import { useMemo } from "react";
import { describeLogEntry } from "../../presentation/simulationLog";
import type { LogEntry } from "../../types/simulation";
import { Panel } from "../ui/Panel";

interface EventLogProps {
  entries: LogEntry[];
}

/**
 * Log of the confrontation, newest first, in plain Spanish.
 *
 * It tells the user which operation happened and why (point 13): convoy
 * decisions with their route and the anti-backtracking rule, every attack,
 * every destroyed machine and the final result.
 *
 * @param props.entries Accumulated log entries.
 */
export function EventLog({ entries }: EventLogProps) {
  const lines = useMemo(() => [...entries].reverse().map(describeLogEntry), [entries]);

  return (
    <Panel title="Bitácora" description="Qué ocurrió y por qué, de lo más reciente a lo más antiguo.">
      {lines.length ? (
        <ol className="max-h-[34rem] space-y-1.5 overflow-y-auto pr-1">
          {lines.map((line, index) => (
            <li key={`${lines.length - index}`} className={`log-line tone-log-${line.tone}`}>
              <span className="log-time">{line.time}</span>
              <span>{line.text}</span>
            </li>
          ))}
        </ol>
      ) : (
        <p className="text-sm text-slate-400">Coloca soldados y pulsa reproducir para empezar.</p>
      )}
    </Panel>
  );
}
