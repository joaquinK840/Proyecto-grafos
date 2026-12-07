import { useEffect, useMemo, useRef } from "react";
import { describeLogEntry } from "../../presentation/simulationLog";
import type { LogEntry } from "../../types/simulation";
import { Panel } from "../ui/Panel";

interface EventLogProps {
  entries: LogEntry[];
  /** Stretch to the parent height instead of a fixed maximum. */
  fill?: boolean;
}

/**
 * Log of the confrontation in chronological order (oldest at the top).
 *
 * It tells the user which operation happened and why (point 13): convoy
 * decisions with their route and the anti-backtracking rule, every attack,
 * every destroyed machine and the final result. When new entries arrive the
 * list scrolls to the bottom so the latest events stay visible.
 *
 * @param props.entries Accumulated log entries, oldest first.
 * @param props.fill Stretch to the parent height (the list scrolls inside it).
 */
export function EventLog({ entries, fill = false }: EventLogProps) {
  const lines = useMemo(() => entries.map(describeLogEntry), [entries]);
  const listRef = useRef<HTMLOListElement>(null);

  useEffect(() => {
    const list = listRef.current;
    if (list) list.scrollTop = list.scrollHeight;
  }, [lines.length]);

  return (
    <Panel title="Bitácora" description="Qué ocurrió y por qué, en orden cronológico." fill={fill}>
      {lines.length ? (
        <ol
          ref={listRef}
          className={`space-y-1.5 overflow-y-auto pr-1 ${fill ? "max-h-[24rem] min-h-0 flex-1 xl:max-h-none" : "max-h-[34rem]"}`}
        >
          {lines.map((line, index) => (
            <li key={index} className={`log-line tone-log-${line.tone}`}>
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
