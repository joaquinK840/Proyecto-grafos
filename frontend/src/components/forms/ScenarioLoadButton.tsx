import { useRef, useState, type ChangeEvent } from "react";
import { FileUp, LoaderCircle } from "lucide-react";
import { errorMessage } from "../../services/errorMessage";

interface ScenarioLoadButtonProps {
  /** Sends the parsed JSON to the backend; must throw if it is rejected. */
  onLoad: (payload: unknown) => Promise<unknown>;
  /** Receives the error message of a failed load, or null after a success. */
  onError: (message: string | null) => void;
}

/**
 * Button that loads a scenario JSON chosen by the user.
 *
 * The user picks the file from the interface (no fixed paths, as the
 * project statement requires). It replaces the old loader card: the scenario
 * name is already shown in the stat cards, and errors are reported to the
 * page through ``onError``.
 *
 * @param props.onLoad Load action provided by the page.
 * @param props.onError Receives the error message (or null on success).
 */
export function ScenarioLoadButton({ onLoad, onError }: ScenarioLoadButtonProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isLoading, setIsLoading] = useState(false);

  /**
   * Read the chosen file, parse it and send it.
   *
   * @param event Change event of the hidden file input.
   */
  async function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    setIsLoading(true);
    onError(null);
    try {
      let payload: unknown;
      try {
        payload = JSON.parse(await file.text());
      } catch {
        throw new Error(`${file.name} no contiene JSON válido.`);
      }
      await onLoad(payload);
    } catch (cause) {
      const reason = errorMessage(cause, "No se pudo cargar el escenario.");
      onError(`No se cargó el escenario. ${reason}`);
    } finally {
      setIsLoading(false);
      event.target.value = "";
    }
  }

  return (
    <>
      <button
        type="button"
        className="button-primary gap-2 text-sm"
        onClick={() => inputRef.current?.click()}
        disabled={isLoading}
      >
        {isLoading ? <LoaderCircle size={15} className="animate-spin" /> : <FileUp size={15} />}
        Cargar escenario
      </button>
      <input
        ref={inputRef}
        type="file"
        accept=".json,application/json"
        onChange={(event) => void handleFileChange(event)}
        className="hidden"
        aria-label="Archivo JSON del escenario"
      />
    </>
  );
}
