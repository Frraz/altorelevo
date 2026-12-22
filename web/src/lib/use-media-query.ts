import { useSyncExternalStore } from "react";

/** Assina uma media query; no servidor (export estático) assume `server`. */
export function useMediaQuery(query: string, server = false) {
  return useSyncExternalStore(
    (onChange) => {
      const m = window.matchMedia(query);
      m.addEventListener("change", onChange);
      return () => m.removeEventListener("change", onChange);
    },
    () => window.matchMedia(query).matches,
    () => server,
  );
}
