import { useEffect, useState } from "react";
import { errorMessage } from "../services/errorMessage";

/**
 * Load a remote resource and keep it in sync with its loader.
 *
 * @param load Memoized function that fetches the data, or `null` to keep
 *        the resource empty (for example when no scenario is loaded or the
 *        feature is switched off). Every time a new function is passed the
 *        data is fetched again, so callers control refetching through the
 *        dependencies of their `useMemo` / `useCallback`.
 * @returns `data` (null until loaded or when disabled), `isLoading` and `error`.
 *
 * How it works: each run of the effect marks itself as current; when a newer
 * run starts (or the component unmounts) the previous one is marked outdated
 * and its answer is ignored, so a slow old request can never overwrite newer
 * data.
 */
export function useAsyncResource<T>(load: (() => Promise<T>) | null) {
  const [data, setData] = useState<T | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!load) {
      setData(null);
      setError(null);
      setIsLoading(false);
      return;
    }

    let isCurrent = true;
    setIsLoading(true);
    setError(null);

    load()
      .then((result) => {
        if (isCurrent) setData(result);
      })
      .catch((cause: unknown) => {
        if (isCurrent) {
          setData(null);
          setError(errorMessage(cause, "No se pudo cargar la información."));
        }
      })
      .finally(() => {
        if (isCurrent) setIsLoading(false);
      });

    return () => {
      isCurrent = false;
    };
  }, [load]);

  return { data, isLoading, error };
}
