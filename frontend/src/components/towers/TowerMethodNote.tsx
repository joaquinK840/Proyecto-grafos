import { Panel } from "../ui/Panel";

/**
 * Static panel that explains how the towers are chosen (point 4), so the
 * interface tells the user why the structures look the way they do.
 */
export function TowerMethodNote() {
  return (
    <Panel title="Cómo se eligen" description="Selección iterativa del punto 4.">
      <ol className="list-decimal space-y-2 pl-4 text-sm leading-6 text-slate-300">
        <li>
          Se construye el árbol <strong>T_E</strong> (Prim, tiempo a pie) desde la base. Solo sus
          candidatos son elegibles.
        </li>
        <li>
          Un corredor está vigilado si su punto medio está a distancia ≤ <strong>R_V</strong> del
          candidato.
        </li>
        <li>
          En cada paso se calcula <strong>S(p) = C(p) / (1 + D_T(B, p) / D₀)</strong> solo con los
          corredores aún sin vigilar, y se elige el mayor.
        </li>
        <li>Empates: menor D_T y luego identificador lexicográfico.</li>
        <li>Se detiene al llegar a K o cuando nadie aporta cobertura nueva.</li>
      </ol>
    </Panel>
  );
}
